# Security policy

## Supported versions

Security fixes go into the latest release of Statystyk (and the development branch
`develop`). Older releases are not patched. Nothing is released yet: until `0.1.0`,
fixes go into `develop`.

## Reporting a vulnerability

Please do not report vulnerabilities in public issues or pull requests.

Use GitHub's private vulnerability reporting: open the **Security** tab of
<https://github.com/Daldek/Statystyk>, choose **Report a vulnerability** and describe
the problem, the affected version and, if possible, how to reproduce it. You get an
answer as soon as the maintainer can read the report; a fix is released as a patch
version and credited in the CHANGELOG unless you prefer otherwise.

## Scope

Statystyk computes on numbers and local files and makes no network request. Its
interfaces come from the framework Szkarpawa, so a defect may lie in either: report it
here when you meet it through Statystyk. Reports about path handling (the sandbox of
the MCP server, `--allow-dir`), the REST server (its key `X-API-Key`, the refusal of
path options, jobs, request sizes), unsafe parsing of input files (CSV, JSON tables,
`hydrolog-series/1`, `nogat-handoff/1`, IMGW-PIB's half-year exports), or the supply
chain of the package (Szkarpawa, NumPy, SciPy) are in scope.
