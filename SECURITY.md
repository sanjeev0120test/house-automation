# Security

## Supported versions

Only the latest `main` branch is supported. Older snapshots and unreleased local copies do not receive security fixes.

## Reporting a vulnerability

Report privately at https://github.com/sanjeev0120test/house-automation/security/advisories/new

Do not open a public issue for a vulnerability.

## ADB and LAN

This project controls the TV over ADB on the local network. Anyone who can reach the TV ADB port can send remote-control commands. Keep Network debugging on a trusted LAN, approve only this computer on the TV, and do not expose the ADB port to the internet.

## Merge policy

The `main` ruleset requires a pull request plus `unit tests` and `secrets scan`.
Pull requests merge only after checks succeed, including Dependabot updates. Non-security major updates stay open until those checks pass.
Direct pushes to `main` are blocked.
