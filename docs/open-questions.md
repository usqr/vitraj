# Open questions: Linux and Windows release

Status: 2026-12-03. Write the answer below each question and commit it to this
branch. An answer that another agent session writes is a proposal. The owner
must confirm the merges and the tag.

## Context

- Open PRs, stacked: #54 -> #55 -> #56. Draft PR #57 is stacked on #56.
- Draft PR #58 (webpage) is based on `main`.
- Dry runs 47137556258 and 47149107293: Linux and Windows passed. GitHub
  cancelled macOS after 15 minutes in the queue, with 0 steps run.
- Nothing is merged, and no tag is pushed.

## Questions

1. Is there a green macOS run for #55 or #56? Give the link. If there is none,
   why does the job not get a `macos-latest` runner?

   Answer:
   Yes: https://github.com/usqr/vitraj/actions/runs/47159030000
   It is a dry run of `aacf7864`, the head of #56, which contains #54 and #55.
   The macOS, Linux and Windows jobs passed, and `publish` was skipped.
   The earlier macOS jobs had 0 steps because no runner was free. Their
   annotation is "The job was not acquired by Runner of type hosted even after
   multiple attempts", with a message about the capacity of macOS arm64. In the
   new run, the macOS job waited 10 minutes and then ran for 3 minutes.
   This can occur again: run the job again if it does.
   The macOS job does not run the tests or the smoke test.

2. Do we merge #54, #55 and #56 without a macOS result? The recommendation is
   to wait for one green run. With #55, a release needs all three jobs.

   Answer:
   Proposal: merge now, in the order #54, #55, #56. The condition "one
   green run" is met. The owner must confirm the merges.
   Local results for `aacf7864` on a Mac (arm64, Python 3.14): 758 tests OK
   (9 skipped), the app freezes and starts, and the tour completes. That venv
   had Pillow 11.2.1, not the pinned 11.3.0.
   Known problems, not from the CI change:
   - The GoTo step of the tour can stop. Draft PR #57 repairs it.
   - F10 did not open Finder in two simulated attempts. Try a real key.
   - `codesign --verify --deep --strict` fails for the local ad-hoc app. The
     normal check passes. The installed app also failed the strict check.
   - The macOS release is not signed with a Developer ID (no secrets).

3. Did "continue" mean "push the release tag"? Is `v2.0.2` the correct version?
   The tag publishes a public release.

   Answer:
   Proposal: not known. This session did not see the message "continue", so do
   not read it as permission to push a tag. Only the owner can answer.
   For the version, the proposal is `v2.1.0`, not `v2.0.2`. The release adds
   Linux and Windows builds, which is a feature and not only a fix. Before the
   tag, correct `CHANGELOG.md`: "Unreleased" lists the media preview, but PR #51
   is already in `v2.0.1`. The changelog has no section for 2.0.1.

4. Where must the `fman.io` links go? Examples: the changelog link in
   `session.py`, and the documentation links in the tutorial and dialogs.

   Answer:
   Proposal: use pages of this repository. Nine links are visible to the user.
   The `fman.io` pages still answer (HTTP 200), so this does not block a release.
   - `session.py` (2 times), changelog: `https://github.com/usqr/vitraj/releases`.
   - `Help` command, custom shortcuts, terminal (2 times), macOS help in the
     tutorial: a section of `README.md`. These sections must be written first.
   - `core/commands/__init__.py:1709`, issues: it opens the issues of
     `mherrmann/fman`. Issues are disabled in this repository. Enable them, then
     link to `https://github.com/usqr/vitraj/issues`.
   - The Zen text (`https://fman.io/zen`): keep it as a credit to the author.
   Separate findings:
   - `usage_helper.py` and `core/commands/__init__.py:243` still show the name
     fman. #56 did not change them.
   - `bin/post-commit` sends commit data to `fman.io` and contains a hard-coded
     secret in a public repository. The hook is not installed in the local
     clone. The proposal is to delete the file.

5. Which `author`, `author_email` and `url` must `src/build/settings/base.json`
   contain? It still has the fman data.

   Answer:
   Proposal: `url` is `https://github.com/usqr/vitraj`. For `author`, use the
   name of the owner or "vitraj contributors". For `author_email`, the owner must
   choose a public address. An agent must not publish a private one. No code in
   `src/main/python/vitraj/impl` or `src/build` reads `author_email` by name.
   `author` is in `public_settings`, so the frozen app contains it.
   Keep the credit to Michael Herrmann in `LICENSE` and `README.md`.

6. What is the production `server_url`? `release.json` does not set it, so
   release builds use `http://127.0.0.1:8000` as the metrics address.

   Answer:
   Proposal: there is no production server, so do not invent a URL. Today, the
   metrics requests of a release go to port 8000 of the computer of the user.
   Usually the connection fails, and the app ignores the error. But if a local
   service listens on that port, the app sends it metrics requests.
   Disable metrics when `server_url` is empty, and set it to empty in
   `release.json`. `appcast_url` in `mac.json` (Sparkle) comes from the same
   value, so remove or replace it in the same PR.
   This is a code change and needs a test. It needs a decision of the owner.

7. Can the repository homepage change from `https://fman.io` to the GitHub
   Pages URL? Pages must first be enabled, with the source "GitHub Actions".

   Answer:
   Proposal: yes, but after the page is live. On 2026-12-03, Pages is not
   enabled (the API gives 404) and `https://usqr.github.io/vitraj/` gives 404.
   The order is:
   1. Publish the release, because the page links to its three assets.
   2. Set Settings > Pages > Source to "GitHub Actions".
   3. Merge #58 and make sure that the page gives 200.
   4. Change the homepage of the repository.
   Until then, `https://github.com/usqr/vitraj` is a better value than
   `https://fman.io`.
