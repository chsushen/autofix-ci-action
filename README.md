# AutoFix-CI-AST

[![tests](https://github.com/chsushen/autofix-ci-action/actions/workflows/tests.yml/badge.svg)](https://github.com/chsushen/autofix-ci-action/actions/workflows/tests.yml)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)

An **experimental GitHub Action and CLI** that tries to fix failing Python tests with an LLM:

1. Runs your test command (or reads a failure log) and parses the pytest traceback.
2. Uses Python's `ast` to find the function or class around the failing line.
3. Sends that code and the error to **Google Gemini**, after redacting common secret patterns
   (GitHub tokens, Google API keys, JWTs, `Bearer` headers, password assignments).
4. Applies the suggested diff, re-runs the tests, and rolls the file back if they still fail
   (up to `max_retries` attempts).
5. If the tests pass, opens a pull request with the diff (unless `dry_run` is set).

> **Status: experimental.** Always review the pull request. A passing test suite does not
> prove the fix is correct, especially if your tests are thin. Your code is sent to Google's
> Gemini API. Patches are tested **in the runner's working tree**, not in an isolated sandbox,
> so LLM-generated code is executed there. Without an API key, only a simple zero-division
> guard fallback is available. Not affiliated with autofix.ci.

## Use as a GitHub Action

```yaml
name: CI with AutoFix

on: [push, pull_request]

permissions:
  contents: write
  pull-requests: write

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: pip install -r requirements.txt pytest
      - name: Run tests
        id: test_run
        run: pytest
        continue-on-error: true
      - name: Try an automatic fix
        if: steps.test_run.outcome == 'failure'
        uses: chsushen/autofix-ci-action@main
        with:
          github_token: ${{ secrets.GITHUB_TOKEN }}
          gemini_api_key: ${{ secrets.GEMINI_API_KEY }}
          # The action runs in its own container, so install your dependencies there too:
          install_command: "pip install -r requirements.txt"
          test_command: "pytest"
```

### Inputs

| Input | Required | Default | Description |
| :--- | :---: | :---: | :--- |
| `github_token` | Yes | | Token with `contents: write` and `pull-requests: write` |
| `gemini_api_key` | Yes | | Google Gemini API key |
| `install_command` | No | `""` | Installs your project's dependencies inside the action container |
| `test_command` | No | `pytest` | Command used to detect failures and check patches |
| `max_retries` | No | `2` | Patch attempts before giving up |
| `log_path` | No | `""` | Existing failure log; if empty, `test_command` is run |
| `repo_dir` | No | `.` | Repository directory relative to the workspace |
| `dry_run` | No | `false` | Check patches but do not push a branch or open a PR |

### Outputs

| Output | Description |
| :--- | :--- |
| `patch_status` | `PASSED`, `FAILED` or `NO_ERROR_FOUND` |
| `pr_url` | URL of the opened pull request |
| `diff` | The applied unified diff |

## Run locally

```bash
pip install -e .
autofix-ci --repo-dir . --test-command "pytest tests/" --gemini-api-key "$GEMINI_API_KEY" --dry-run
```

## Tests

```bash
pip install pytest && pytest
```

The tests cover log parsing, AST scope extraction, secret redaction, patch apply/rollback and
the action's input handling. They do not call the Gemini API.

## Known limitations

- Python / pytest only; single-file patches.
- The default model is `gemini-2.5-flash`; Google may retire it, so check the model name.
- There is no evaluation yet of how often the generated fixes are correct.

## License

Apache License 2.0, see [LICENSE](LICENSE). Author: Sushen Chunduri.
