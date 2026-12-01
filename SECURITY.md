# Security policy

## Supported versions

charter is in beta. Only the latest release gets security fixes. Upgrade to it before you report a problem.

## Report a vulnerability

Do not open a public issue, pull request or discussion for a security problem.

Report it privately through [GitHub's vulnerability reporting](https://github.com/openingmove/charter/security/advisories/new). The report goes only to the maintainers.

Include:

- The output of `charter --version`, your operating system and your Python version.
- What an attacker can do, and what they need first. For example: write access to a knowledge base, a crafted `charter.yaml`, or a crafted plugin.
- The smallest steps that reproduce the problem.

Report only a problem that you reproduced yourself. Do not send findings from a scanner or an AI agent that you have not checked.

If you cannot use GitHub's vulnerability reporting, open a public issue that asks for a security contact. Put no details of the problem in that issue. A maintainer then gives you a private contact address.

## What to expect

A maintainer replies to the report. When the problem is confirmed, the fix goes into a release, and the release notes describe it after the release is out.

## Not a vulnerability

`charter validate`, `charter new` and `charter plugin run` start the commands of enabled plugins with your permissions. This is documented behaviour. Run charter only on knowledge bases that you trust, as you would their build scripts. See [Plugins](docs/guide/Plugins.md).

A report that a plugin you enabled can run code is not a vulnerability. A way to make charter run code that the contract did not enable is one.
