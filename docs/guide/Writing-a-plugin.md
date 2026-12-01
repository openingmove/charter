# Writing a plugin

A plugin is a check for a rule that only your knowledge base has. This page builds one from start to finish: `word-limit`, which reports each note that is longer than a set number of words. It is written in Python, but a plugin can be written in any language. [Plugins](Plugins.md) is the full reference; this page uses only the parts you need to start.

The finished plugin is in [`examples/word-limit`](../../examples/word-limit): a small recipe knowledge base with the plugin in `tools/word-limit/`. Run the commands below in that folder to see the output this page shows. You can also follow along in your own knowledge base: the steps are the same, but the notes, word counts and paths in the output are your own. You need charter ([Install](Install.md)) and [uv](https://docs.astral.sh/uv/), which runs the plugin's Python script.

## 1. Write the manifest

A plugin is a directory that holds a manifest, `charter-plugin.yaml`, and the plugin's code. Put it beside your `charter.yaml` or in a folder below it.

`tools/word-limit/charter-plugin.yaml`:

```yaml
charter_plugin: 1
id: word-limit
version: 0.1.0
description: "Notes stay under a word limit."
run: ["uv", "run", "--script", "check.py"]
needs: [body]
config_schema:
  type: object
  properties: {max_words: {type: integer, minimum: 1}}
  required: [max_words]
  additionalProperties: false
```

- `id` is the name that enables the plugin in `charter.yaml`. It also starts every diagnostic code the plugin reports.
- `run` is the command that starts the plugin, as a list of arguments. charter runs it in the plugin's directory, without a shell, so it works the same on Windows, macOS and Linux.
- `needs: [body]` asks charter to include each note's text in the request. Without it, the plugin gets each note's path, kind, frontmatter, links, headings and tags, but not its text.
- `config_schema` is a JSON Schema for the plugin's parameters. Here the plugin takes one: `max_words`, a whole number of at least 1. `additionalProperties: false` makes a misspelt parameter an error instead of a value the plugin never reads.

## 2. Write the check

The plugin reads one JSON request on stdin and writes one JSON response on stdout.

`tools/word-limit/check.py`:

```python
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

print(json.dumps({"protocol": "charter-plugin/1", "diagnostics": diagnostics}))
```

- The comment block at the top declares the script's Python version and its dependencies ([PEP 723](https://peps.python.org/pep-0723/)). `uv run --script` reads it and runs the script with no setup step. This script needs nothing outside the standard library.
- `params` holds the values the contract gives the plugin.
- `targets` lists the notes this run checks. `index.notes` can hold more notes than that, so the plugin checks only the targets.
- `body` is the note's text after its frontmatter. It is there because the manifest says `needs: [body]`.
- Each diagnostic names its note's `path`, as the request gave it. A diagnostic can also give a `line`. This one leaves it out, because the rule is about the whole note.

## 3. Enable it in the contract

Enable the plugin under `checks:` in `charter.yaml`, with its id as the key. This is the example's whole contract. In a knowledge base that already has a contract, add only the `word-limit` entry under `checks:`.

`charter.yaml`:

```yaml
charter: 1
root: notes

kinds:
  recipe:
    description: "A dish and how to make it."
    path: "Recipes/{title}.md"
    fields:
      kind: {type: string, required: true}
      title: {type: string, required: true, matches_filename: true}

checks:
  word-limit:
    source: tools/word-limit
    with: {max_words: 120}
```

`source` is the plugin's directory, relative to `charter.yaml`. `with` holds the plugin's parameters. charter checks them against the manifest's `config_schema` when it loads the contract: with `max_words: 0`, the contract fails to load.

## 4. Run the plugin on its own

`charter plugin run word-limit` runs only this plugin and reports what it found. While you develop a plugin, it helps to see the exact request the plugin gets. `--dump-input` writes that request to stdout instead of running the plugin. Send it to the script and you see the plugin's raw response:

```console
$ charter plugin run word-limit --dump-input | uv run --script tools/word-limit/check.py
{"protocol": "charter-plugin/1", "diagnostics": [{"path": "Recipes/Bread.md", "severity": "error", "code": "word-limit/too-long", "message": "The note has 195 words; the limit is 120.", "hint": "Split it into two notes."}]}
```

This pipe also works in PowerShell. The example's notes are plain ASCII text. Windows PowerShell 5.1 re-encodes text that passes through a pipe, so if your notes hold other characters, use PowerShell 7 to replay a request. To edit the request and try the plugin on it again, save it to a file first:

```
charter plugin run word-limit --dump-input > request.json
```

Then send the file to the plugin. In a POSIX shell:

```
uv run --script tools/word-limit/check.py < request.json
```

PowerShell has no `<` redirect. Use a pipe instead:

```
Get-Content request.json | uv run --script tools/word-limit/check.py
```

The paths in the request and the response are relative to the knowledge-base root, `notes`.

## 5. Validate

`charter validate` runs the plugin together with the built-in checks:

```console
$ charter validate --all
notes/Recipes/Bread.md
        error    word-limit/too-long  The note has 195 words; the limit is 120.
        hint: Split it into two notes.

1 error, 0 warnings, 0 infos (profile: commit)
```

The plugin reported `Recipes/Bread.md`. charter puts the root, `notes/`, in front of it. Shorten the note below 120 words, and `charter validate --all` reports no problems. Only the body counts, the text after the frontmatter. Its headings and list items count too.

## Next steps

[Plugins](Plugins.md) explains everything this page left out:

- `scope` and `triggers`, which control which notes a plugin gets and when it runs.
- `needs: [before]`, which gives the plugin the earlier version of changed files.
- `hook`, `timeout_ms`, `requires` and `docs`, the plugin's rules shown in the agent rulebook.
- What happens when a plugin fails.
- Installing plugins from git with `charter plugin add`, and managing them.

`checks.word-limit.severity` and [severity profiles](Severity-profiles.md) change a plugin diagnostic's severity, as they do for the built-in checks.
