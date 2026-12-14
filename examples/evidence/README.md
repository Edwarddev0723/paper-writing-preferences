# A claim with two sources

The [draft](draft.md) and [readings](observations.csv) form a synthetic example. From the skill directory, run `python3 scripts/check_evidence.py examples/evidence/map.json`. To adapt the [map](map.json), put a copy beside your local sources outside version control.

| Field | What to record |
| --- | --- |
| `id` | A unique identifier with 1–8 uppercase letters, a hyphen, and 1–8 digits |
| `draft` | A relative filename, one-based line number, exact text on that line, and SHA-256 of the entire file |
| `sources` | One or more source pointers of the same shape. For a PDF, use authorized local notes that identify the original version, page, and table. The checker reads only the notes. |
| `scope` | Conditions and comparison unit under which the statement holds |
| `countercheck` | A possible counterexample or limitation and what the review found |
| `state` | `reviewed` for author review, `partial` for partial support, `contradicted` for contrary evidence, or `pending` for an open check |

`LINKS_INTACT` means every row is marked reviewed and the pointers, excerpts, and hashes passed the mechanical checks. A source pointing to the same file, line, and excerpt as the draft triggers review. Distinct pointers still require a judgment about meaning. If sources are unavailable, use `pending` with an empty `sources` array. Review affected passages before updating any hashes.

Use UTF-8 text files within the map directory or its subdirectories, at most 8 MiB each. The checker never changes the map. To compute a file digest, run the following with your own file path.

```sh
python3 -c "import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())" FILE
```
