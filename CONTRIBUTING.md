# Contributing

EnvMedic aims to make first-pass project diagnostics useful and safe to share.

- Discuss new checks in an issue before making large changes.
- Add tests for new behaviour, including error cases.
- Run `python -m unittest discover -s tests -v`.
- Never print environment values, file contents, absolute project paths or command output by default.
- Do not execute project scripts, install dependencies, modify files or contact external services during diagnostics.
- Use synthetic secrets in test fixtures. Do not attach real .env files to issues.
- Contributions must be yours to license under the MIT License.

Report the operating system, Python version, expected behaviour and a minimal synthetic reproduction in bug reports.
