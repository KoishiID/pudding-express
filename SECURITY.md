# Reporting a security concern

Please use **Security → Report a vulnerability** on the hosting repository if enabled. If that option is absent, request a private reporting channel from the maintainer without disclosing details in a public issue. Do not post tokens, private activity, or sensitive logs. Include the revision, platform, expected behavior and a minimal synthetic example in private.

Only the current release candidate is being evaluated. The rendering CLI needs no credentials. The separate opt-in setup helper uses an existing GitHub CLI login; inspect the source and plan before authorizing any changes. It writes two images into a directory you choose; use a directory you control. Do not run untrusted PRs with write tokens. The public calendar endpoint can change or become unavailable.
