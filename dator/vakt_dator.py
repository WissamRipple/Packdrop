"""Packtowns vakt på en vanlig dator: ser till att GitHub kollar butikerna var tionde minut så länge datorn är på.

GitHubs egen klocka hoppar över många rundor, då kan det gå 40 minuter. Datorn frågar aldrig butikerna själv:
de flesta av dem svarar inte en vanlig hemadress. Är datorn av går GitHub vidare i sin egen takt.
Inloggningen till GitHub sköts av Git och Windows, inget lösenord finns här.
"""
import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HEM = REPO.parent
GREN = os.environ.get("PACKTOWN_GREN", "data")
RUNDA = 120  # så ofta tittar den efter (sekunder)
VILA = 540    # så länge ska det gå mellan kollerna (sekunder)
TYST = {"creationflags": 0x08000000} if os.name == "nt" else {}  # inget svart fönster
if (HEM / "git" / "cmd").exists():  # egen kopia av Git, när datorn inte hade någon
    os.environ["PATH"] = f"{HEM / 'git' / 'cmd'}{os.pathsep}{os.environ.get('PATH', '')}"
for _ in ("PYTHONHOME", "PYTHONPATH"):  # kan komma från andra program
    os.environ.pop(_, None)
MILJO = {**os.environ, "PYTHONUTF8": "1", "GIT_TERMINAL_PROMPT": "0"}


def git(*a, var=REPO, **k):
    r = subprocess.run(["git", "-C", str(var), *a], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180, env={**MILJO, "GCM_INTERACTIVE": "never"}, **TYST, **k)
    if r.returncode:
        raise RuntimeError(f"git {a[0]}: {r.stderr.strip()[-300:]}")
    return r.stdout.strip()


def logga(t):
    fil = HEM / "vakten.txt"
    if fil.exists() and fil.stat().st_size > 300_000:
        fil.write_text(fil.read_text("utf-8", "replace")[-100_000:], "utf-8")
    with fil.open("a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + t + "\n")
    print(t, flush=True)


def vack():
    """Ber GitHub kolla butikerna nu. Lagret, larmen och notiserna sköts där, precis som när datorn är av."""
    svar = git("credential", "fill", input="protocol=https\nhost=github.com\n\n")
    nyckel = re.search(r"^password=(.+)$", svar, re.M).group(1)
    adress = re.search(r"github\.com[/:]([^/]+/[^/]+?)(\.git)?$", git("remote", "get-url", "origin")).group(1)
    q = urllib.request.Request(f"https://api.github.com/repos/{adress}/actions/workflows/vakt.yml/dispatches", json.dumps({"ref": "main"}).encode(),
                               {"Authorization": "Bearer " + nyckel, "Accept": "application/vnd.github+json", "User-Agent": "Packtown-vakten"})
    urllib.request.urlopen(q, timeout=30).read()


def runda(vackt):
    """Väcker GitHub om butikerna inte har kollats på ett tag. Ger tiden för senaste väckningen."""
    git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{GREN}:refs/remotes/origin/{GREN}")
    alder = time.time() - int(git("log", "-1", "--format=%ct", f"origin/{GREN}"))
    if vackt and (alder < VILA or time.time() - vackt < VILA):
        return vackt
    vack()
    logga(f"Klart, GitHub kollar butikerna nu. Förra kollen var för {alder / 60:.0f} minuter sedan")
    return time.time()


def uppdatera():
    """Hämtar nya butiker och rättningar. Ändras det här programmet startar det om sig."""
    fore = git("rev-parse", "HEAD")
    git("pull", "-q", "--ff-only", "origin", "main")
    if fore != git("rev-parse", "HEAD") and git("diff", "--name-only", fore, "HEAD", "--", "dator/vakt_dator.py"):
        logga("Uppdaterad, startar om")
        subprocess.Popen([sys.executable, str(Path(__file__).resolve())], env=MILJO, **TYST)
        os._exit(0)


def ensam():
    """Bara en vakt åt gången, även om den startas två gånger."""
    import socket
    s = socket.socket()
    for _ in range(10):  # efter en omstart kan den gamla hinna leva någon sekund
        try:
            s.bind(("127.0.0.1", 47613))
            return s
        except OSError:
            time.sleep(1)
    sys.exit("Vakten är redan igång")


def main():
    las = ensam()  # noqa: F841, låset gäller så länge programmet lever
    logga("Vakten startar")
    senast = vackt = 0
    while True:
        start = time.time()
        try:
            if start - senast > 3600 and GREN == "data":
                uppdatera()
                senast = start
            vackt = runda(vackt)
        except Exception as e:  # nätet är nere, datorn vaknade nyss och så vidare
            logga(f"Rundan hoppades över: {e}")
        if "--en" in sys.argv:
            return
        time.sleep(max(60, RUNDA - (time.time() - start)))


if __name__ == "__main__":
    main()
