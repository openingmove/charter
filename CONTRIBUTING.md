# Contributing to charter

Thank you for helping. charter takes bug reports, feature requests, documentation fixes and code.

charter is in beta. The command line and the contract format (`charter: 1`) can still change before 1.0. Discuss a large change in an issue before you write it.

## Report a bug

Open an issue with the bug report form. Include:

- The output of `charter --version`.
- Your operating system and Python version.
- The smallest `charter.yaml` and notes that show the problem. Invent the notes. Do not paste private content.
- The command you ran, the output you got and the output you expected. `--format json` output helps.

A bug that you can reproduce on one platform only is still a bug. charter must behave the same on Windows, macOS and Linux.

## Ask for a feature

Open an issue with the feature request form. Describe the problem first, then the change you want. Tell us what your knowledge base needs that the contract cannot say today.

A rule that only your knowledge base needs belongs in a plugin, not in charter. [Writing a plugin](docs/guide/Writing-a-plugin.md) builds one step by step, and [Plugins](docs/guide/Plugins.md) is the full reference.

charter keeps configurable behaviour in `charter.yaml`. A request for a new contract key, a new diagnostic code or a change to an existing rule gets a design discussion in the issue before anyone writes code.

## Report a security problem

Do not open a public issue for a security problem. Report it privately through [GitHub's vulnerability reporting](https://github.com/openingmove/charter/security/advisories/new). [`SECURITY.md`](SECURITY.md) tells you what to include.

## Send a pull request

1. Fork the repository and create a branch from **`dev`**. `main` holds releases only.
2. Make one logical change per pull request. Put unrelated changes in separate pull requests.
3. Add or change tests for every change in behaviour (see [Tests](#tests)).
4. Update the user manual in `docs/guide/` when a change is visible to users. The wiki is a copy of `docs/guide/`. Do not edit the wiki.
5. Add a line under `## Unreleased` in `CHANGELOG.md` for a change that users can see. Write what changed for the user, not how the code changed. Do not cite issue or pull request numbers there.
6. Open the pull request against **`dev`**, not `main`. A pull request against `main` gets retargeted.
7. Make sure the `ci-ok` check passes. CI runs on every pull request that is not a draft.

A maintainer reviews and merges. Small, focused pull requests get reviewed first.

### Set up

charter uses [uv](https://docs.astral.sh/uv/) and supports every Python version that is not end-of-life (today 3.11 to 3.15).

```
uv sync
uv run pytest
```

`uv run` can rewrite `uv.lock`. Do not commit a change to `uv.lock` unless your pull request changes a dependency.

### Tests

- Tests drive the command line in-process against small invented knowledge bases in `tests/fixtures/`.
- Each fixture has an `expected.json` with the `--format json` output. After an intentional output change, run `uv run pytest --update-golden` and read the diff before you commit it.
- Write the test first. A test that fails before your change and passes after it is the best proof of a fix.
- Some tests depend on how the file system treats names (letter case, Unicode normal form). These tests skip themselves when the local file system cannot run them. CI runs them on Linux, macOS and Windows. [`AGENTS.md`](AGENTS.md) tells you how to run them locally.

### Ground rules for code

[`AGENTS.md`](AGENTS.md) holds the ground rules for everyone who changes the code, human or agent. In short:

- **Cross-platform.** No shell scripts (`.sh`, `.ps1`) in the product. Anything that runs is Python or a plain argument list.
- **The contract is the source of truth.** Do not special-case in code what a knowledge base can configure.
- **Editor-agnostic.** No editor defines what is valid.
- **One diagnostics model.** A built-in check must be expressible through the interface an external plugin uses.

[`CONTEXT.md`](CONTEXT.md) defines charter's words: knowledge base, note, kind, contract, rulebook and the others. Use these words in code, tests, docs and pull requests.

### Commits

Write a commit subject that says what changed, in the imperative: `validate: report a gap in a contiguous collection`. Use one commit per logical change.

## AI-assisted contributions

AI agents wrote much of charter, and we welcome contributions made with them. The rules are the same for every contribution. These points matter most when an agent did the work:

- **You own what you submit.** Read every line before you open the pull request. Be ready to explain the change and to answer review comments yourself.
- **Run it.** Run `uv run pytest` and try the change on a real knowledge base. Do not submit code that you have not run.
- **Say so.** If an agent wrote most of the change, write one line in the pull request description that says which agent. This is not a penalty. It tells the reviewer what to look for.
- **Keep it small.** Do not send bulk pull requests across the code base ("fix all typos", "modernize the code") that nobody asked for. Open an issue first.
- **Verify reports.** An issue or security report must describe a problem you reproduced. Do not send findings from a scanner or an agent that you have not checked.
- **Point your agent at the rules.** Agents read [`AGENTS.md`](AGENTS.md) by default. Make sure yours did.

The maintainer can close a pull request or issue that does not follow these points without a full review.

## License

charter is MIT-licensed. By sending a contribution, you agree that it is licensed under the [MIT License](LICENSE) of this repository.
