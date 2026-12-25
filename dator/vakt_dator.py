"""Packtowns vakt på en vanlig dator: kollar butikerna var femte minut så länge datorn är på.

Läget delas med GitHub genom grenen data. Är datorn av tar GitHub över av sig självt.
Skriver bara till grenen data. Inloggningen till GitHub sköts av Git och Windows, inget lösenord finns här.
"""
import json, os, re, subprocess, sys, time, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
HEM = REPO.parent
DATA = HEM / "data"
GREN = os.environ.get("PACKTOWN_GREN", "data")
RUNDA = 300
FILER = ("lager.json", "larm.json", "varor.json", "priser.json", "vila.json", "logg.txt")
PYTHON = sys.executable.replace("pythonw.exe", "python.exe")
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


def ids():
    return [l["id"] for l in json.loads((DATA / "larm.json").read_text("utf-8"))["larm"]]


def vack(nya, sha):
    """Ber GitHub skicka direktnotisen. Rätten att skicka ligger hos Google och GitHub, inte på den här datorn."""
    svar = git("credential", "fill", input="protocol=https\nhost=github.com\n\n")
    nyckel = re.search(r"^password=(.+)$", svar, re.M).group(1)
    adress = re.search(r"github\.com[/:]([^/]+/[^/]+?)(\.git)?$", git("remote", "get-url", "origin")).group(1)
    q = urllib.request.Request(f"https://api.github.com/repos/{adress}/actions/workflows/notis.yml/dispatches",
                               json.dumps({"ref": "main", "inputs": {"sha": sha, "ids": ",".join(nya)}}).encode(),
                               {"Authorization": "Bearer " + nyckel, "Accept": "application/vnd.github+json", "User-Agent": "Packtown-vakten"})
    urllib.request.urlopen(q, timeout=30).read()


def runda():
    git("fetch", "-q", "--depth", "1", "origin", f"+refs/heads/{GREN}:refs/remotes/origin/{GREN}")
    fore_sha = git("rev-parse", f"origin/{GREN}")
    if not DATA.exists():
        git("worktree", "prune")
        git("worktree", "add", "-q", "--detach", str(DATA), fore_sha)
    git("reset", "-q", "--hard", fore_sha, var=DATA)
    fore = set(ids())
    r = subprocess.run([PYTHON, "-u", str(REPO / "vakt" / "vakt.py"), str(DATA)], capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900, env=MILJO, **TYST)
    (DATA / "logg.txt").write_text("Från datorn\n" + r.stdout + r.stderr, "utf-8")
    if r.returncode:
        raise RuntimeError("ingen butik svarade: " + (r.stderr or r.stdout)[-300:])
    nya = [i for i in ids() if i not in fore]
    git("add", *[f for f in FILER if (DATA / f).exists()], var=DATA)
    git("-c", "user.name=vakt", "-c", "user.email=vakt@users.noreply.github.com", "commit", "-q", "--amend", "--reset-author", "-m", "Läget nu", var=DATA)
    sha = git("rev-parse", "HEAD", var=DATA)
    # Har GitHub hunnit före gäller dess läge. Då kastas den här rundan, annars kan samma vara larma två gånger.
    git("push", "-q", f"--force-with-lease=refs/heads/{GREN}:{fore_sha}", "origin", f"HEAD:refs/heads/{GREN}", var=DATA)
    if nya and GREN == "data":
        vack(nya, sha)
    logga(f"Klart, {len(nya)} nya larm")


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
    senast = 0
    while True:
        start = time.time()
        try:
            if start - senast > 3600 and GREN == "data":
                uppdatera()
                senast = start
            runda()
        except Exception as e:  # nätet är nere, datorn vaknade nyss och så vidare
            logga(f"Rundan hoppades över: {e}")
        if "--en" in sys.argv:
            return
        time.sleep(max(60, RUNDA - (time.time() - start)))


if __name__ == "__main__":
    main()
