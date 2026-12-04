"""Checks profiler.json: fields required by the SLM import and the referenced playbook."""
import json
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
definition = json.loads((root / "profiler.json").read_text())
errors = []

if not re.fullmatch(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", definition.get("id", "")):
    errors.append("id must be a UUID")
if not definition.get("name"):
    errors.append("name is missing")
if not re.fullmatch(r"\d+\.\d+", definition.get("playbookContract", "")):
    errors.append("playbookContract must be MAJOR.MINOR")
action = definition.get("action", {})
if action.get("actionClass") != "AnsibleAction":
    errors.append("action.actionClass must be AnsibleAction")
if "repo" in action or "ref" in action:
    errors.append("action must not contain repo/ref (set by the import)")
playbook = action.get("playbook")
if not playbook or not (root / playbook).is_file():
    errors.append(f"playbook '{playbook}' does not exist")
image = action.get("image")
if image is not None and not image.startswith("ghcr.io/eclipse-slm/"):
    errors.append("image must be in ghcr.io/eclipse-slm/")

if errors:
    sys.exit("profiler.json: " + "; ".join(errors))
print("profiler.json OK")
