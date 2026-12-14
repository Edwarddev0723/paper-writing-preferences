# Privacy and security

Keep private papers, review notes, personal preferences and trial outputs outside the repository. Use synthetic examples for reports. A local Git ignore rule cannot protect a file that is already tracked.

The Python helpers run locally and make no network requests. The release checker runs tests and scripts in the current checkout. Inspect the code before running it. The helpers do not control the behavior, permissions, retention or network use of your editor or model provider. Only open documents you trust. Run unfamiliar files in an isolated environment. The DOCX utilities inspect selected XML parts and never execute macros. They do not sanitize files for redistribution.

- `inspect_docx.py` prints aggregate settings. `check_draft.py` prints counts and changed categories. Neither removes metadata from your source.
- `preferences.py bind` stores selected enum values outside the checkout. Project keys are hashes of local paths, not encryption. Use `show` to inspect them.
- Evidence maps contain source excerpts. Evaluation folders may contain verbatim responses and the blind-review key. Keep them private. Share only the review sheet and a blank rating sheet with a reviewer.
- Never pass private manuscript fragments as command-line arguments. Check a rendered export and its document properties before external sharing.

Report security concerns through private vulnerability reporting if available, or contact the maintainer privately. If no private channel is available, request one without publishing sensitive details. Never include credentials or private files in an issue.
