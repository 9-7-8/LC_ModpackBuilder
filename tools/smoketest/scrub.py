"""python -I tools/smoketest/scrub.py <file> [...]   (added 2026-12-02)
Makes game logs safe to publish, in place: the Windows user folder becomes %USERPROFILE%, Steam IDs, the machine name,
the Windows user name, the in-game player names and private/LAN IP addresses (except 127.0.0.1 / 0.0.0.0) are replaced.
Prints what it changed, and any other dotted number with four parts left in, for a look by eye (most are versions)."""
import os, re, sys

USER = os.environ.get("USERNAME", "")
MACHINE = os.environ.get("COMPUTERNAME", "")
HOME = os.environ.get("USERPROFILE", "")
_words = os.path.join(os.path.expanduser("~"), ".git-name-check", "names.txt")
PRIVATE = [w.strip() for w in open(_words, encoding="utf-8") if w.strip()] if os.path.exists(_words) else []

def scrub(text, side):
    n = {}
    def sub(pat, rep, flags=re.I):
        nonlocal text
        text, k = re.subn(pat, rep, text, flags=flags)
        if k: n[pat[:40]] = n.get(pat[:40], 0) + k
    if HOME:
        for sep in ("\\\\", "\\", "/"):
            sub(re.escape(HOME.replace("\\", sep)), "%USERPROFILE%")
    sub(r"[A-Z]:[\\/]+Users[\\/]+[^\\/\s\"']+", "%USERPROFILE%")
    sub(r"76561\d{12}", "<steamid>")
    if MACHINE: sub(r"\b" + re.escape(MACHINE) + r"\b", "<machine>")
    if USER: sub(r"\b" + re.escape(USER) + r"\b", "<user>")
    for name in PRIVATE:   # private words, from the list the pre-push hook uses (kept outside every repo)
        sub(re.escape(name), "<user>")
    # LAN mode gives every player the name "PlayerName" (no Steam); call them by role
    sub(r"\bPlayerName\b", side.capitalize(), 0)
    priv = r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01])|100\.(?:6[4-9]|[7-9]\d|1[01]\d|12[0-7])|169\.254)\.\d{1,3}\.\d{1,3}\b"
    sub(priv, "<ip>")
    sub(r"(?<=address[: ])\s*\d{1,3}(?:\.\d{1,3}){3}\b(?<!127\.0\.0\.1)(?<!0\.0\.0\.0)", "<ip>")
    return text, n

for path in sys.argv[1:]:
    side = "host" if os.path.basename(path).startswith("host") else "client"
    raw = open(path, encoding="utf-8", errors="replace").read()
    new, n = scrub(raw, side)
    open(path, "w", encoding="utf-8", newline="").write(new)
    quads = sorted(set(re.findall(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", new)) - {"127.0.0.1", "0.0.0.0"})
    print(os.path.basename(path), n, ("four-part numbers left: " + ", ".join(quads[:20])) if quads else "")
