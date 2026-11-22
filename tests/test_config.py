import pytest

from lab_utils.config import get_env


def test_default_value_is_returned(monkeypatch):
    monkeypatch.delenv("SOME_UNSET_VAR", raising=False)
    assert get_env("SOME_UNSET_VAR", "fallback") == "fallback"


def test_required_variable_raises_when_missing(monkeypatch):
    monkeypatch.delenv("SOME_UNSET_VAR", raising=False)
    with pytest.raises(RuntimeError):
        get_env("SOME_UNSET_VAR", required=True)
