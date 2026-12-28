"""Unit tests for openrv.core.runner."""

import sys

import pytest

from openrv.core.runner import run_tool


def test_run_tool_captures_stdout_and_returncode() -> None:
    result = run_tool([sys.executable, "-c", "print('hello')"])
    assert result.ok is True
    assert result.returncode == 0
    assert result.stdout.strip() == "hello"
    assert result.stderr == ""
    assert result.timed_out is False
    assert result.error is None


def test_run_tool_captures_nonzero_exit_and_stderr() -> None:
    result = run_tool([sys.executable, "-c", "import sys; sys.stderr.write('boom\\n'); sys.exit(3)"])
    assert result.ok is False
    assert result.returncode == 3
    assert "boom" in result.stderr


def test_run_tool_rejects_bare_string() -> None:
    with pytest.raises(TypeError):
        run_tool("echo hello")  # type: ignore[arg-type]


def test_run_tool_rejects_empty_args() -> None:
    with pytest.raises(ValueError):
        run_tool([])


def test_run_tool_rejects_non_string_arg() -> None:
    with pytest.raises(TypeError):
        run_tool([sys.executable, 123])  # type: ignore[list-item]


def test_run_tool_handles_missing_executable() -> None:
    result = run_tool(["nonexistent-openrv-test-binary-xyz"])
    assert result.ok is False
    assert result.returncode is None
    assert result.error is not None
    assert "not found" in result.error


def test_run_tool_handles_timeout() -> None:
    result = run_tool([sys.executable, "-c", "import time; time.sleep(5)"], timeout=0.1)
    assert result.ok is False
    assert result.timed_out is True
    assert result.returncode is None
    assert result.error is not None
    assert "timed out" in result.error


def test_run_tool_does_not_invoke_shell() -> None:
    # Shell metacharacters must be passed literally, not interpreted.
    result = run_tool([sys.executable, "-c", "import sys; print(sys.argv[1])", "a; echo injected"])
    assert result.ok is True
    assert result.stdout.strip() == "a; echo injected"
