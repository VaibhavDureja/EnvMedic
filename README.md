# EnvMedic

**First aid for broken development environments.** A small, read-only Python CLI for diagnosing common setup problems without sharing your secrets.

[![Tests](https://github.com/VaibhavDureja/EnvMedic/actions/workflows/tests.yml/badge.svg)](https://github.com/VaibhavDureja/EnvMedic/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## Why?

When a project fails to start, the cause can be as simple as a missing executable, an absent environment variable or conflicting lockfiles. EnvMedic provides a quick first-pass report that you can inspect before asking a developer or AI assistant for help.

## Quick start

Requires Python 3.9 or newer. No runtime dependencies.

```sh
git clone https://github.com/VaibhavDureja/EnvMedic.git
cd EnvMedic
python envmedic.py check --path /path/to/project
```

On Windows, use your project directory path and substitute `py` if necessary.

To install the CLI from the downloaded source (requires pip and setuptools build tooling):

```sh
python -m pip install .
envmedic check --path /path/to/project
```

## Example report

Illustrative output for a Node project with no lockfile and two absent environment keys:

```text
[OK] tool:git: available on PATH
[OK] tool:node: available on PATH
[OK] tool:npm: available on PATH
[WARN] node:lockfile: no lockfile found
[INFO] node:dependencies: node_modules absent; dependencies may use another layout
[WARN] env:keys: 2 expected key(s) absent from .env and process environment
```

## Options

| Option | Purpose |
| --- | --- |
| `--path DIRECTORY` | Diagnose a project directory; defaults to the current directory |
| `--json` | Emit structured JSON with a schema version |
| `--show-keys` | Include absent variable names, never their values |
| `--strict` | Exit with code 1 if any warning is reported |

## What it checks

- Git, Python, Node and npm availability on PATH, as relevant to the project.
- Python project manifests and the presence of a local virtual environment.
- Node lockfile conflicts and the presence of node_modules.
- Missing variable names by comparing .env.example, .env.sample or .env.template with .env and the process environment.

## Privacy and limitations

EnvMedic does not execute project commands, install dependencies, send data over the network or modify project files. Default diagnostic reports omit environment names, values and absolute paths. Review any report before sharing it.

This is a first-pass diagnostic, not a dependency installer or security audit. It does not check versions, validate installed packages, evaluate dotenv expressions or verify that a declared environment value is nonempty. Some setups intentionally do not have a local virtual environment or lockfile. See [SECURITY.md](SECURITY.md).

## Development

```sh
python -m unittest discover -s tests -v
```

Seven regression tests passed locally on Python 3.13. Cross-platform GitHub Actions checks are configured; check the workflow for actual results.

## Project status

Version 0.1.0 is available as source. No PyPI publication or binary release yet.

Planned: version compatibility diagnostics, additional manifest checks and better dotenv parsing. Contributions and reproducible bug reports are welcome.

- [Contributing](CONTRIBUTING.md)
- [Security](SECURITY.md)
- [Changelog](CHANGELOG.md)

MIT licensed. Maintained by [Vaibhav Dureja](https://github.com/VaibhavDureja).
