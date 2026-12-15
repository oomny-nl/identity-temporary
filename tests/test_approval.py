from datetime import UTC, datetime

from demo import Request, approve, run
from relations import Relations


def test_scenario():
    run()


def test_excess_duration_never_writes():
    at = datetime.now(UTC)
    store = Relations()
    assert not approve(store, Request("operator-3", "publish", 16), "reviewer-2", at)
    assert not store.check("operator-3", "publish", at)
