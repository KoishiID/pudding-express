# Reporting a security concern

The optional [local agent tools](docs/AGENT_BRIDGE.md) are stdio only. Use a dedicated workspace, not a home directory. Tool image responses can be seen by the connected client. Treat HTML as active content: only open deliveries produced by a trusted installation. Unknown submissions belong in the validated JSON/PNG import path.

Please use **Security → Report a vulnerability** on the hosting repository if enabled. If that option is absent, request a private reporting channel from the maintainer without disclosing details in a public issue. Do not post tokens, private activity, or sensitive logs. Include the revision, platform, expected behavior and a minimal synthetic example in private.

The [optional GitHub App connector](docs/CONNECT.md) requires a dedicated trusted origin and separate deployment. Never log tokens, callback URLs or form bodies. No secrets belong in Pages. The user must approve the exact generator repository, and the server must confirm ownership, workflow, path and file version before writing. The GitHub Contents grant covers the selected repository, not just a single file. Use a separate generator fork only.

Only the current release candidate is being evaluated. The rendering CLI needs no credentials. The separate opt-in setup helper uses an existing GitHub CLI login; inspect the source and plan before authorizing any changes. It writes two images into a directory you choose; use a directory you control. Do not run untrusted PRs with write tokens. The public calendar endpoint can change or become unavailable.

The optional [image server](docs/EMBED.md) serves public files only, with mandatory TLS and no user authentication. Use a separate, trusted catalog; never store keys, private fixtures, personal settings or unreviewed uploads there. Keep it on loopback behind a maintained HTTPS reverse proxy for externally accessible sites. The renderer and API accept no remote skin URL. Only use local skin files you have reviewed.
