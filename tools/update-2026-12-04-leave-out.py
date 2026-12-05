"""Add the 'leave out' advice from broken-mods-plan.md (QUEUE 5m, 2026-12-04) to six mods' notes.

Statuses are not touched (only the owner sets them). Re-running is safe: a note already holding the advice is skipped.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data", "mods.json")

COVERED = ("Leave it out: on v81 it calls Coroner.API.SetCauseOfDeath with a nullable cause that Coroner 2.4.2 "
           "no longer has (an error every frame), and Coroner Integrations (same author, maintained) already covers {0}.")

ADVICE = {
    "Turkeysteaks/CoronerBiodiversity": COVERED.format("Biodiversity"),
    "Turkeysteaks/CoronerScopophobia": COVERED.format("Scopophobia"),
    "Turkeysteaks/CoronerTheCabinet": COVERED.format("The Cabinet"),
    "EliteMasterEric/CoronerMimics": ("Leave it out: on v81 it calls a Coroner.API.SetCauseOfDeath overload Coroner 2.4.2 "
                                      "no longer has (an error every frame). Only needed with Mimics; recheck if Mimics is added."),
    "elmish/LCJailbird": ("Leave it out: it ships the same asset bundle as SCPequipment's jailbird, so the two clash "
                          "(\"another AssetBundle with the same files is already loaded\"). Use SCPequipment's jailbird."),
    "The_Autumn_Reign/SCP_Videos_Redone_The_2nd_Time": ("Leave it out: one video's path is 264 characters inside a mod-manager "
                                                        "profile, over Windows' 260 limit, so it can't install. No patch can fix a file path."),
}


def main():
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    found = set()
    for mod in data["mods"]:
        advice = ADVICE.get(mod.get("id"))
        if not advice:
            continue
        found.add(mod["id"])
        note = mod.get("notes") or ""
        if advice in note:
            continue
        mod["notes"] = (note + " " + advice).strip()
        print("noted:", mod["id"])
    missing = set(ADVICE) - found
    if missing:
        raise SystemExit("not in data: " + ", ".join(sorted(missing)))
    with open(DATA, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
