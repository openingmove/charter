# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Reports each targeted note whose body has more words than `max_words`."""

import json
import sys

request = json.loads(sys.stdin.buffer.read().decode("utf-8"))
max_words = request["params"]["max_words"]
targets = set(request["targets"])

diagnostics = []
for note in request["index"]["notes"]:
    if note["path"] not in targets:
        continue
    words = len(note["body"].split())
    if words > max_words:
        diagnostics.append({
            "path": note["path"],
            "severity": "error",
            "code": "word-limit/too-long",
            "message": f"The note has {words} words; the limit is {max_words}.",
            "hint": "Split it into two notes.",
        })

sys.stdout.write(json.dumps({"protocol": "charter-plugin/1", "diagnostics": diagnostics}))
