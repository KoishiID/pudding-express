# Contributing to Pudding Express

English and Chinese are welcome. A small reproduction or a careful review is useful even without a patch. Treat contributors respectfully; critique the change, not the person. No harassment, spam, private data or unsolicited mass-generated patches.

## Fork and open a pull request

The contribution path is separate from generating your own profile images. You do not need to enable the publishing workflow to contribute.

1. Find an issue or explain the use case. Check for active work and agree on scope. Fork the *source repository*, not someone's profile.
2. Copy the HTTPS URLs from GitHub. Replace YOUR_LOGIN below; if you renamed your fork, use its actual name.

~~~sh
git clone https://github.com/YOUR_LOGIN/pudding-express.git
cd pudding-express
git remote add upstream https://github.com/KoishiID/pudding-express.git
git fetch upstream
git switch -c fix/landing-score upstream/main
~~~

3. Make one focused change, add an appropriate test, run the checks below, and review your staged diff. The following paths are examples, not a request to edit both files:

~~~sh
git status --short
git add -- src/pudding_express/render.py tests/test_route.py
git diff --cached --check
git diff --cached
git commit -m "fix: credit desserts only after landing"
git push -u origin fix/landing-score
~~~

4. Open a PR from the topic branch on your fork to the upstream main branch. Link the issue, include evidence and note remaining limitations. Push follow-up commits to that same branch; do not force-push shared work. Never propose the generated output branch as a PR.

## Commit convention

Use **type: short imperative summary**, optionally **type(scope): summary**. Choose feat, fix, docs, test, perf, refactor, build, ci or chore. Summarize user-visible behavior or engineering intent, not the editing process. Keep unrelated changes separate. Explain non-obvious tradeoffs, verification steps and breaking changes in the body. Examples: **perf(gif): skip unchanged pixels**, **docs: explain fork permissions**. These are review conventions, not automated commit rejection rules.

## Before coding

1. Check open and recently closed issues and PRs. If someone is working on the same thing, offer a missing test or ask how to help. Confirm new dependencies, changes to scoring, and visual redesigns with the maintainer before implementing.
2. Branch from current main. Keep one observable change per PR. Small commits are fine. Suggested titles: fix: preserve the previous GIF on failure, or feat: add a new dessert flavor.
3. Use Python 3.11+, an isolated environment and the following commands from the project root:

~~~sh
python -m pip install -e ".[dev]"
python -m ruff format --check src tests tools
python -m ruff check src tests tools
python -m unittest discover -s tests -v
python -m pudding_express --demo
~~~

## Review contract

- Describe the user problem, before/after behavior, command and observed result. Add a failing test for bugs where practical. For visuals, attach a small demo still or loop using synthetic data and check the static image too. Never commit raw calendars or generated user exports.
- Use descriptive snake_case names and short English comments for invariants, not narration. Keep calendar I/O in calendar.py, movement and scoring rules in route.py / render.py, pixel drawing in art.py / sweets.py and encoding in gif.py.
- Preserve the three-column center, one visit per active date, and credit only on landing. No external network in tests. Do not add write permissions to CI for PRs.
- Disclose meaningful AI assistance and what you personally verified. You remain responsible for reviewing, testing and explaining the change. Submit only material you can license under MIT. For art, include source and redistribution terms in docs/PROVENANCE.md.
- Update the same PR after review. Maintainers should confirm reproduction, inspect the diff and preview, verify CI, then merge or explain what is missing. These are review expectations, not enforced branch protection.

## First contributions

Try a synthetic test for two adjacent months at year-end, or improve an error message for an unavailable profile. Discuss scope before starting. Do not paste credentials, personal calendars or private logs. For sensitive reports see [SECURITY.md](SECURITY.md).
