# Release checklist

Use a trusted, clean checkout. Verification reads local files and runs project code. Python 3.9 or newer suffices. No credentials or manuscript are required.

## Prepare

- For a tagged release, set the `VERSION` constant in `scripts/verify_release.py` and the latest [changelog heading](CHANGELOG.md) to the same version number. Update the stable download and checksum links in both READMEs. Check that license terms cover every contribution. Review the Git history as well as the current diff before changing visibility.
- Review each entry in `scripts/verify_release.py`. Update its file list intentionally. No raw papers, personal identifiers, private sources, blind keys or user profiles belong in a release.
- Confirm that the localized README commands and skill picker still work. Try a single sentence, a figure with a training-only input, an immutable equation and a review-only request. Record any untested host or manual step.
- Inspect diagrams at print size and in grayscale. Run the [paired evaluation](evals/README.md) after writing changes and disclose what changed after testing. Report unfavorable findings, unresolved issues and any missing human review.

## Verify and package

Run from the root with only intended edits staged. The packaging example also uses the shell and `shasum`. `--tracked` requires Git. It checks the Git index against the allowed list, rejects unstaged changes to tracked files and checks staged whitespace. The default check also works in an extracted package.

```sh
out=$(mktemp -d)
version=$(python3 -B -c 'from scripts.verify_release import VERSION; print(VERSION)')
archive="paper-writing-preferences-v$version.zip"
python3 -B scripts/verify_release.py --tracked --package "$out/$archive"
(cd "$out" && shasum -a 256 "$archive" > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
python3 -m zipfile -e "$out/$archive" "$out/unpacked"
python3 -B "$out/unpacked/paper-writing-preferences/scripts/verify_release.py"
```

The archive contains only the listed files under a single directory. Packaging refuses to replace an existing archive. The digest identifies those archive bytes. Byte identity across different compression libraries is not guaranteed. Local checks cover file inclusion, relative links, named SVG elements, gallery regeneration, test cases and an example evidence map. Review the content manually for sensitive information. No automated check certifies privacy, editorial quality, research claims or a publication format.

## Confirm delivery

Only publish to a destination and visibility explicitly approved by its owner. Verify the exact release commit and tag against a fresh copy, run verification there, and compare its archive digest using the same toolchain. Test any update with a clean installation. If a local checkout contains personal changes, leave it intact. To compare versions, install the earlier tag in a separate temporary directory. Preserve local settings and manuscripts outside the checkout.
