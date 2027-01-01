"""Ser efter att Packtown mår bra, en gång om dygnet, utan att någon behöver göra något: python skotsel.py <ut.json>

Är något för gammalt startas jobbet om. Hjälper inte det, eller behöver en människa göra något (som att förnya domänen), skrivs det i ett
ärende på GitHub. GitHub mejlar då ägaren. När allt är bra igen stängs ärendet av sig självt.
"""
import json, os, re, socket, ssl, subprocess, sys, time, urllib.request
from datetime import datetime, timezone

REPO = os.environ.get("GITHUB_REPOSITORY", "WissamRipple/Packdrop")
TITEL = "Packtown behöver hjälp"
# gren, fil, jobb, startas om efter så här många timmar, ärende efter så här många
DELAR = [("data", "larm.json", "vakt.yml", 1, 12, "Lagret i butikerna"), ("forbok", "minne.json", "forbok.yml", 3, 36, "Förbokningarna"), ("tillbehor", "tillbehor.json", "tillbehor.yml", 4, 36, "Tillbehören"),
         ("automater", "automater.json", "automater.yml", 4, 72, "Kortautomaterna"), ("historik", "priser.json", "historik.yml", 30, 120, "Prishistoriken"), ("lankar", "lankar.json", "lankar.yml", 30, 120, "Länkprovet")]


def gh(*a):
    return subprocess.run(["gh", *a], capture_output=True, text=True, timeout=90)


def alder(gren):
    """Timmar sedan grenen senast sparades."""
    r = gh("api", f"repos/{REPO}/commits/{gren}", "--jq", ".commit.committer.date")
    return (time.time() - datetime.fromisoformat(r.stdout.strip().replace("Z", "+00:00")).timestamp()) / 3600 if r.returncode == 0 else None


def doman(namn="packtown.se"):
    """Dagar tills domänen går ut, enligt Internetstiftelsen. None om det inte gick att läsa."""
    with socket.create_connection(("whois.iis.se", 43), timeout=30) as s:
        s.sendall(namn.encode() + b"\r\n")
        svar = b""
        while bit := s.recv(4096):
            svar += bit
    return dagar(svar.decode("utf-8", "replace"))


def dagar(svar, nu=None):
    m = re.search(r"^expires:\s*(\d{4}-\d\d-\d\d)", svar, re.M)
    return (datetime.fromisoformat(m[1]).replace(tzinfo=timezone.utc) - (nu or datetime.now(timezone.utc))).days if m else None


def sida(adress):
    return urllib.request.urlopen(urllib.request.Request(adress, headers={"User-Agent": "Packtown skotsel"}), timeout=40).read().decode("utf-8", "replace")


def certifikat(namn="packtown.se"):
    with socket.create_connection((namn, 443), timeout=30) as s, ssl.create_default_context().wrap_socket(s, server_hostname=namn) as t:
        return (ssl.cert_time_to_seconds(t.getpeercert()["notAfter"]) - time.time()) / 86400


def kolla():
    fel, rader = [], []
    for gren, _, jobb, om, hjalp, namn in DELAR:
        a = alder(gren)
        rader.append(f"{namn}: {'gick inte att läsa' if a is None else f'{a:.1f} timmar gammalt'}")
        if a is None or a > om:
            rader.append(f"  startar {jobb}: {'ok' if gh('workflow', 'run', jobb, '-R', REPO, '--ref', 'main').returncode == 0 else 'gick inte'}")
        if a is not None and a > hjalp:
            fel.append(f"**{namn}** har inte uppdaterats på {a / 24:.1f} dygn, fast jobbet `{jobb}` startats om. Titta på senaste körningen under fliken Actions.")
    for vad, f in (("domänen", doman), ("certifikatet", certifikat)):
        try:
            d = f()
        except Exception as e:
            d = None
            rader.append(f"{vad}: {type(e).__name__} {e}")
        rader.append(f"{vad}: {'okänt' if d is None else f'{d:.0f} dagar kvar'}")
        if d is not None and d < (45 if vad == "domänen" else 8):
            fel.append(f"**packtown.se går ut om {d} dagar.** Förnya den hos Hostup. Annars slutar adressen att fungera." if vad == "domänen" else
                       f"**Certifikatet för packtown.se går ut om {d:.0f} dagar.** Gå till Settings, Pages, ta bort adressen packtown.se, spara, skriv in den igen och spara.")
    try:
        assert "Packtown" in sida("https://packtown.se/"), "sidan är tom"
        rader.append("packtown.se svarar")
    except Exception as e:
        rader.append(f"packtown.se: {e}")
        try:  # en enda miss kan vara nätet
            time.sleep(60)
            sida("https://packtown.se/")
        except Exception:
            fel.append(f"**packtown.se svarar inte** ({type(e).__name__}). Kolla att domänen är betald hos Hostup och att Pages är på under Settings.")
    return fel, rader


def arende(fel):
    r = gh("issue", "list", "-R", REPO, "--state", "open", "--search", f'"{TITEL}" in:title', "--json", "number,body")
    oppna = json.loads(r.stdout or "[]") if r.returncode == 0 else []
    if fel:
        text = "\n\n".join(fel) + "\n\nHur allt hänger ihop står i [KOR-VIDARE.md](../blob/main/KOR-VIDARE.md). Det här ärendet stängs av sig självt när allt fungerar igen."
        if not oppna:
            r = gh("issue", "create", "-R", REPO, "--title", TITEL, "--body", text, "--assignee", REPO.split("/")[0])
            print("Ärende:", r.stdout.strip() or r.stderr.strip())
        elif oppna[0]["body"].strip() != text.strip():
            gh("issue", "edit", str(oppna[0]["number"]), "-R", REPO, "--body", text)
    else:
        for o in oppna:
            gh("issue", "close", str(o["number"]), "-R", REPO, "--comment", "Allt fungerar igen.")
            print("Stängde ärende", o["number"])


def vakna():
    """GitHub stänger av scheman i projekt där inget händer. Alla som stängts av slås på igen."""
    r = gh("api", f"repos/{REPO}/actions/workflows?per_page=100", "--jq", '.workflows[] | select(.state=="disabled_inactivity") | .id')
    for id in r.stdout.split():
        gh("api", "-X", "PUT", f"repos/{REPO}/actions/workflows/{id}/enable")
        print("Slog på", id)


if __name__ == "__main__":
    vakna()
    if os.environ.get("PROV") == "ja":
        arende(["Det här är bara ett prov. Inget är fel."])
        time.sleep(20)
    fel, rader = kolla()
    print("\n".join(rader), *[f"::warning::{f}" for f in fel], sep="\n")
    arende(fel)
