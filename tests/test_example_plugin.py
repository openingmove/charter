"""The word-limit example plugin works, and the "Writing a plugin" tutorial shows it exactly as it is.

The tutorial marks each file it shows with a caption line, `path`: (relative to the example), followed by the file's
code block. It shows a command's output as a `console` block whose first line is `$ <command>`.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / "examples" / "word-limit"
PLUGIN = EXAMPLE / "tools" / "word-limit"
TUTORIAL = ROOT / "docs" / "guide" / "Writing-a-plugin.md"

SHOWN_FILES = ["tools/word-limit/charter-plugin.yaml", "tools/word-limit/check.py", "charter.yaml"]
VALIDATE_COMMAND = "charter validate --all"
REPLAY_COMMAND = "charter plugin run word-limit --dump-input | uv run --script tools/word-limit/check.py"

TOO_LONG = {
    "path": "notes/Recipes/Bread.md",
    "line": None,
    "severity": "error",
    "code": "word-limit/too-long",
    "message": "The note has 195 words; the limit is 120.",
    "hint": "Split it into two notes.",
}

CAPTIONED = re.compile(r"^`([^`\n]+)`:\n\n```[\w-]*\n(.*?)^```$", re.MULTILINE | re.DOTALL)
CONSOLE = re.compile(r"^```console\n\$ ([^\n]+)\n(.*?)^```$", re.MULTILINE | re.DOTALL)


def _tutorial():
    return TUTORIAL.read_text(encoding="utf-8").replace("\r\n", "\n")


def _console(command):
    shown = {found: output for found, output in CONSOLE.findall(_tutorial())}
    assert command in shown, f"the tutorial shows no `$ {command}` block"
    return shown[command]


def _dump(charter):
    return charter("plugin", "run", "word-limit", "--dump-input", cwd=EXAMPLE)


def _replay(request):
    """Runs the example's check.py on a request, as the tutorial's replay step does."""
    result = subprocess.run(
        [sys.executable, "check.py"], cwd=PLUGIN, input=request.encode("utf-8"), capture_output=True, check=True
    )
    return json.loads(result.stdout.decode("utf-8"))


def test_the_example_reports_only_the_long_note(charter):
    result = charter("validate", "--all", "--format", "json", cwd=EXAMPLE)

    assert result.exit_code == 1
    assert result.json()["diagnostics"] == [TOO_LONG]


def test_replaying_the_dumped_request_gives_the_same_diagnostic(charter):
    dumped = _dump(charter)

    assert dumped.exit_code == 0, dumped.stderr
    response = _replay(dumped.stdout)
    assert response["protocol"] == "charter-plugin/1"
    plugin_side = {key: value for key, value in TOO_LONG.items() if key not in ("path", "line")}
    assert response["diagnostics"] == [{"path": "Recipes/Bread.md", **plugin_side}]


@pytest.mark.parametrize("relative", SHOWN_FILES)
def test_the_tutorial_shows_each_example_file_as_it_is(relative):
    shown = dict(CAPTIONED.findall(_tutorial()))

    assert relative in shown, f"the tutorial shows no `{relative}` block"
    assert shown[relative] == (EXAMPLE / relative).read_text(encoding="utf-8").replace("\r\n", "\n")


def test_the_tutorial_shows_the_real_validate_output(charter):
    result = charter("validate", "--all", cwd=EXAMPLE)

    assert _console(VALIDATE_COMMAND) == result.stdout


def test_the_tutorial_shows_the_real_replay_output(charter):
    dumped = _dump(charter)

    assert json.loads(_console(REPLAY_COMMAND)) == _replay(dumped.stdout)
