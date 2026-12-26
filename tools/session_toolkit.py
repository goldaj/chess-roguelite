"""Compare synthetic or explicitly supplied encounter histories offline."""
import argparse
import json
import os
import subprocess
import sys
from types import ModuleType

from pathlib import Path
from tools.campaign_balance import summarise_played_sessions

REVISION = "523e0e49f1f8b31658f267d4bbf9733318e4a02c"
ENTRY = "tools/game-development/balancing/session_summary.py"


def load_audit(toolkit):
    """Read only the reviewed Git objects, even when another branch is checked out."""
    def blob(path):
        return subprocess.check_output(
            ["git", "--no-replace-objects", "-C", str(toolkit), "cat-file", "blob", REVISION + ":" + path],
            env={**os.environ, "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1"},
            stderr=subprocess.PIPE,
        )

    catalog = json.loads(blob("catalog/capabilities.json"))
    if not any(item["id"] == "game-balance-tooling" and item["status"] == "available"
               and ENTRY in item["entrypoints"] for item in catalog["capabilities"]):
        raise ValueError("Pinned capability unavailable")
    common = ModuleType("common")
    audit = ModuleType("toolkit_audit")
    exec(compile(blob(ENTRY.rsplit("/", 1)[0] + "/common.py"), "common.py", "exec"), common.__dict__)
    previous = sys.modules.get("common")
    try:
        sys.modules["common"] = common
        exec(compile(blob(ENTRY), ENTRY, "exec"), audit.__dict__)
    finally:
        if previous is None:
            del sys.modules["common"]
        else:
            sys.modules["common"] = previous
    return audit


PROFILE = {
    "history_key": "campaign_balance_history",
    "group_fields": {
        "stage": list(range(1, 7)),
        "route": ["steady", "safe", "risk"],
        "ai_difficulty": ["easy", "normal", "hard"],
    },
    "result_field": "result", "victory": "victory", "defeat": "defeat",
}


def compare(meta, audit):
    expected = summarise_played_sessions(meta)
    result = audit.summarise_played_sessions(meta, PROFILE)
    if result != expected:
        raise ValueError("Encounter summaries disagree")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--toolkit", required=True)
    parser.add_argument("--history", required=True, type=Path)
    args = parser.parse_args()
    try:
        meta = json.loads(args.history.read_text(encoding="utf-8"))
        if not isinstance(meta, dict):
            raise ValueError("Expected an object with campaign_balance_history")
        print(json.dumps(compare(meta, load_audit(args.toolkit)), indent=2))
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
