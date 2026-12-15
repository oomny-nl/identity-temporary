"""A colleague approves one task, bounded by the policy and the target clock."""

from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta

from evidence import Decision, Evidence
from principals import authenticate
from relations import Relations, post


@dataclass(frozen=True)
class Request:
    requester: str
    task: str
    minutes: int


def approve(store: Relations, request: Request, reviewer: str, start: datetime) -> bool:
    """Enforce separation of duties before the target receives a grant."""
    data = dict(asdict(request), reviewer=reviewer)
    result = post("http://policy:8181/v1/data/municipality/approve", {"input": data})["result"]
    if type(result) is not bool:
        raise ValueError("Invalid approval")
    if result:
        end = start + timedelta(minutes=request.minutes)
        store.grant(request.requester, request.task, start, end)
    return result


def run() -> None:
    store = Relations()
    log = Evidence("identity-temporary")
    start = datetime.now(UTC)
    request = Request(authenticate("operator-3"), "publish", 15)
    end = start + timedelta(minutes=request.minutes)

    def use(at: datetime, expected: bool, en: str, nl: str) -> None:
        allowed = store.check(request.requester, request.task, at)
        log.record(
            Decision(
                request.requester,
                request.task,
                "C-17",
                allowed,
                "active_window",
                request.requester,
                end.isoformat(),
            ),
            expected,
            en,
            nl,
        )

    def review(reviewer: str, expected: bool, en: str, nl: str) -> None:
        result = approve(store, request, authenticate(reviewer), start)
        log.record(
            Decision(
                reviewer,
                "approve",
                request.task,
                result,
                "two_people",
                request.requester,
                end.isoformat(),
            ),
            expected,
            en,
            nl,
        )

    use(start, False, "No standing permission.", "Geen permanent recht.")
    review("operator-3", False, "Self-approval refused.", "Eigen aanvraag goedkeuren geweigerd.")
    review(
        "reviewer-2", True, "A colleague approves 15 minutes.", "Een collega keurt 15 minuten goed."
    )
    use(start, True, "Publication permitted.", "Publicatie toegestaan.")
    use(end, False, "At 15 minutes the grant expires.", "Precies na 15 minuten vervalt het recht.")
    store.revoke(request.requester, request.task)
    start = end + timedelta(minutes=5)
    end = start + timedelta(minutes=request.minutes)
    review("reviewer-2", True, "A second task starts.", "Een tweede taak begint.")
    use(start, True, "The new grant is active.", "Het nieuwe recht is actief.")
    store.revoke(request.requester, request.task)
    use(start + timedelta(seconds=30), False, "Task closed early.", "Taak voortijdig afgesloten.")


if __name__ == "__main__":
    run()
