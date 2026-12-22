# Maintainer checklist

- [ ] Decide the public repository name, check for naming conflicts and confirm code, art and dependency terms. Confirm the MIT notice and authorship. Verify a private security reporting channel before inviting disclosures.
- [ ] Review the exact file list, including dotfiles. Check for personal identifiers, snapshots, local paths, tokens, logs and build artifacts. Git ignore rules do not remove tracked files or protect secrets.
- [ ] Build from a clean checkout, install the wheel outside the checkout, run the offline demo, lint and tests. Confirm --user separately if network is available. Decode the GIF through its final frame and inspect the still.
- [ ] In a disposable public copy, run the optional profile workflow on the default branch. Verify summary, both images, identical re-run and opt-out. Never grant writes to PR tests.
- [ ] Check the read-only GitHub Actions matrix after publishing a candidate branch. Local checks are not hosted CI. Review PRs before merging; configure branch protection separately if desired.
- [ ] Verify documentation links, note calendar compatibility, known limitations and upgrade steps, update the version and changelog, then tag the exact reviewed commit. Record checksums for distributed assets. A public Git release is separate from a package registry release.
- [ ] To roll back, identify the last working release and publish a corrective version; do not rewrite shared history. Revert any separately adopted profile image references if needed.
