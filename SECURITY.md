# Security and privacy

EnvMedic reads only selected project metadata and dotenv-style files locally, and does not execute external commands or make network requests. Default reports contain counts and fixed diagnostic text, not variable names or values. The optional --show-keys flag can reveal variable names; inspect all reports before sharing them.

The dotenv parser is deliberately limited to simple KEY=value and export KEY=value lines; it does not evaluate substitutions or reliably parse multiline dotenv syntax. Presence does not imply a usable or nonempty value. The tool is not a secret scanner, security audit, dependency resolver or sandbox. Run it only on trusted local project directories.

Report security issues via GitHub private vulnerability reporting if enabled, or request a private channel in an issue without including sensitive details. No response-time guarantee is offered.
