## Summary
Describe what this PR adds or updates and which Blood version (e.g. `v0.0.25`) you verified against.

## Related Issue
Closes #

## Verification Checklist
- [ ] `python scripts/search_kb.py --verify --ci` passes (`exit 0`)
- [ ] `python brain_cli.py build` passes (`exit 0`)
- [ ] `python -m pytest tests/test_blood_brain.py -v` passes
- [ ] All citations, DOIs, URLs, and syntax examples are verified against real upstream sources (`anomalyco/blood`, **not** `jkindrix/blood`)
- [ ] Zero secrets, API keys, or personal local absolute paths added
- [ ] If `.blood` files were changed, noted whether `blood check`, `blood lint`, and `blood test` were run

## Contributor Credit
How would you like to be credited in release notes / Community Showcase (GitHub handle, name, or project link)?
