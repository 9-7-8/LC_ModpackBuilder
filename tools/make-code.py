"""python -I tools/make-code.py <ModpackBuilder.r2z> --yes
Turns a modpack file from the page into an r2modman / Thunderstore Mod Manager share code ("Import profile" -> "From code").
This UPLOADS the profile to Thunderstore (their legacy profile endpoint, the same one the mod managers use), so it needs
the owner's yes each time; --yes is the reminder. The page can't do it itself: Thunderstore blocks browser requests to it (no CORS).
Codes expire on Thunderstore's side after a while; make a fresh one when sharing."""
import base64, json, sys, urllib.request
if "--yes" not in sys.argv:
    sys.exit("This uploads to Thunderstore. Re-run with --yes once the owner has said yes.")
data = open(sys.argv[1], "rb").read()
body = b"#r2modman\n" + base64.b64encode(data)
req = urllib.request.Request("https://thunderstore.io/api/experimental/legacyprofile/create/", data=body, method="POST",
                             headers={"Content-Type": "application/octet-stream", "User-Agent": "modpack-builder"})
key = json.load(urllib.request.urlopen(req, timeout=60))["key"]
print("Share code:", key)
