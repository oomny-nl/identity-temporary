package municipality

import rego.v1

default approve := false

approve if {
    input.reviewer == "reviewer-2"
    input.requester == "operator-3"
    input.reviewer != input.requester
    input.task == "publish"
    input.minutes > 0
    input.minutes <= 15
}
