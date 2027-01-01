# ORION Repo-Root Verification Tests

These tests and vectors deliberately live **outside** the distributed `skills/`
and `agents/` package so the release gate is never self-certifying (SR-04).

Run all tests from the repository root:

```bash
python -B -m unittest discover -s tests -p "test_*.py" -v
```

Run the repo-wide secret, personal-path, and stray-script scanner:

```bash
python -B tests/scan_secrets.py
```
