import json

import pytest

import bao_lab


@pytest.mark.parametrize(
    "response",
    [
        (401, {"errors": ["permission denied"]}),
        (403, {"errors": ["server error"]}),
        (403, {"errors": ["permission denied", "unrelated"]}),
        (404, {}),
        (500, {}),
    ],
)
def test_refuse_other_errors(monkeypatch, response):
    status, data = response
    monkeypatch.setattr(bao_lab, "call", lambda *_: (status, json.dumps(data)))
    with pytest.raises((RuntimeError, ValueError)):
        bao_lab.check("synthetic", "C-17", 403)


def test_wrong_report(monkeypatch):
    monkeypatch.setattr(bao_lab, "call", lambda *_: (200, b'{"data":{"report":"C-18"}}'))
    with pytest.raises(ValueError):
        bao_lab.check("synthetic", "C-17", 200)


@pytest.mark.parametrize("seconds", [0, -1, 60, True])
def test_issue_rejects_bad_lifetime(seconds):
    with pytest.raises(ValueError, match="approved minute"):
        bao_lab.issue("synthetic", seconds)
