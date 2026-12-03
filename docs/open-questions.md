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

2. Do we merge #54, #55 and #56 without a macOS result? The recommendation is
   to wait for one green run. With #55, a release needs all three jobs.

   Answer:

3. Did "continue" mean "push the release tag"? Is `v2.0.2` the correct version?
   The tag publishes a public release.

   Answer:

4. Where must the `fman.io` links go? Examples: the changelog link in
   `session.py`, and the documentation links in the tutorial and dialogs.

   Answer:

5. Which `author`, `author_email` and `url` must `src/build/settings/base.json`
   contain? It still has the fman data.

   Answer:

6. What is the production `server_url`? `release.json` does not set it, so
   release builds use `http://127.0.0.1:8000` as the metrics address.

   Answer:

7. Can the repository homepage change from `https://fman.io` to the GitHub
   Pages URL? Pages must first be enabled, with the source "GitHub Actions".

   Answer:
