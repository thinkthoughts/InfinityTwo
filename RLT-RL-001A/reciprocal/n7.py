"""Control N-7: the RLCore export with the proof of one theorem replaced by the proof of another."""
import json
TARGET, SOURCE = "RL.alternating_persists", "RL.stages_add"


def alter(path, exp) -> tuple[bytes, int]:
    """(the altered export, the number of records changed: 1)"""
    lines = path.read_text().splitlines(); old, new = (exp.declarations[x].value_ie for x in (TARGET, SOURCE)); hit = 0
    for i, l in enumerate(lines):
        if '"thm":' in l[:200]:
            d = json.loads(l)
            if "thm" in d and d["thm"].get("value") == old and d["thm"].get("type") == exp.declarations[TARGET].type_ie: d["thm"]["value"] = new; lines[i] = json.dumps(d, separators=(",", ":")); hit += 1
    return ("\n".join(lines) + "\n").encode(), hit
