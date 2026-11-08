"""Keep Gemini (agy CLI) inside the BattleField folder.

How the lock works (tested 2026-11-07):
- agy runs headless WITHOUT --dangerously-skip-permissions. Headless mode cannot ask, so anything not explicitly allowed
  is refused: Gemini can't run terminal commands, and can't write outside BattleField.
- Two holes come from your global agy settings (~/.gemini/config/config.json), which pre-approve some reads
  (e.g. all of Desktop\\Dev) and commands (ls, Get-Content, git log, npx, ...). A deny rule beats an allow rule, so this
  script denies, for the BattleField project only:
    * every file and folder beside each folder on the path C:\\ -> ... -> BattleField (agy has no wildcards, so the list
      is rebuilt from disk before every run and new items are covered next run);
    * every command the global settings pre-approve, plus history-changing git commands.
- A single deny on a parent folder would also block BattleField (deny wins), which is why siblings are listed one by one.

    python _tools/agy_scope.py          # rewrite the rules, print how many
    python _tools/agy_scope.py --show   # print the rules only
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # ...\Devv\BattleField
PROJECT_ID = "4ebbaaf8-dae6-4c94-96fa-43fa3225ceb0"   # agy project named "BattleField"
GEM = Path.home() / ".gemini" / "config"
CFG = GEM / "projects" / f"{PROJECT_ID}.json"

FIXED_DENY = [
    "command(git push)", "command(git reset)", "command(git clean)", "command(git checkout)",
    "command(git rebase)", "command(git commit)", "command(rm)", "command(Remove-Item)", "command(del)",
    "command(curl)", "command(Invoke-WebRequest)", "command(python)", "command(bash)", "command(powershell)",
    "command(pwsh)", "command(cmd)",
]


def global_command_denies():
    """Deny, for this project, every command the user's global agy settings pre-approve."""
    try:
        g = json.loads((GEM / "config.json").read_text(encoding="utf-8"))
        allow = g["userSettings"]["globalPermissionGrants"]["allow"]
    except (OSError, KeyError, ValueError):
        return []
    out = []
    for rule in allow:
        m = re.match(r"(command|unsandboxed)\((.*)\)$", rule, re.S)
        if m:
            out.append(f"command({m.group(2)})")
    return out


def sibling_denies():
    rules = []
    chain = [ROOT, *ROOT.parents]                       # BattleField, Devv, Dev, Desktop, user, Users, C:\
    for child, parent in zip(chain, chain[1:]):
        try:
            entries = list(parent.iterdir())
        except OSError:
            continue
        for p in entries:
            if p.name.lower() == child.name.lower():
                continue
            rules.append(f"read_file({p})")
            rules.append(f"write_file({p})")
    return rules


def main():
    deny = list(dict.fromkeys(FIXED_DENY + global_command_denies() + sibling_denies()))
    if "--show" in sys.argv:
        print("\n".join(deny))
        return
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    cfg["permissionGrants"] = {
        "permissionGrants": {
            "allow": [f"read_file({ROOT})", f"write_file({ROOT})"],
            "deny": deny,
        },
        "v2Migrated": True,
    }
    CFG.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"agy scope: BattleField only ({len(deny)} deny rules written to {CFG.name})")


if __name__ == "__main__":
    main()
