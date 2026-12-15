package municipality_test

import rego.v1
import data.municipality.approve

request := {"reviewer": "reviewer-2", "requester": "operator-3", "task": "publish", "minutes": 15}

test_approval if {
    approve with input as request
}

test_refusal if {
    every change in [{"minutes": 0}, {"minutes": 16}, {"task": "other"}, {"reviewer": "operator-3"}] {
        not approve with input as object.union(request, change)
    }
}
