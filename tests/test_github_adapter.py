import pytest

from mimo_reviewer.github_adapter import parse_pr_url


def test_parse_pr_url_ok():
    pr = parse_pr_url("https://github.com/Mankgrxxx/mimo-code-reviewer/pull/42")
    assert pr.owner == "Mankgrxxx"
    assert pr.repo == "mimo-code-reviewer"
    assert pr.number == 42


def test_parse_pr_url_bad():
    with pytest.raises(ValueError):
        parse_pr_url("https://gitlab.com/foo/bar/pull/1")
