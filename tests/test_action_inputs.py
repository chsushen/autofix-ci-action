"""The Docker action passes inputs as INPUT_* environment variables; parsing must work."""

import sys

from src.main import parse_args


def test_parse_args_reads_action_env(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["autofix-ci"])
    monkeypatch.setenv("INPUT_DRY_RUN", "false")
    monkeypatch.setenv("INPUT_MAX_RETRIES", "3")
    monkeypatch.setenv("INPUT_INSTALL_COMMAND", "pip install -r requirements.txt")
    args = parse_args()
    assert args.dry_run is False
    assert args.max_retries == 3
    assert args.install_command == "pip install -r requirements.txt"


def test_parse_args_dry_run_true(monkeypatch):
    monkeypatch.setattr(sys, "argv", ["autofix-ci"])
    monkeypatch.setenv("INPUT_DRY_RUN", "true")
    assert parse_args().dry_run is True


def test_multiline_output_uses_delimiter(tmp_path, monkeypatch):
    from src.main import set_github_output

    out = tmp_path / "out.txt"
    out.write_text("")
    monkeypatch.setenv("GITHUB_OUTPUT", str(out))
    set_github_output("diff", "line1\nline2")
    set_github_output("patch_status", "PASSED")
    text = out.read_text()
    assert "diff<<AUTOFIX_EOF\nline1\nline2\nAUTOFIX_EOF\n" in text
    assert "patch_status=PASSED\n" in text
