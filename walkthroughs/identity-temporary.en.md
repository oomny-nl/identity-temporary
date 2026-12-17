# When does temporary access end?

[Back to the lab](../README.md) · [Recording · 64 s](identity-temporary.en.mp4)

Lindevoort   /   Local run · synthetic case · paced replay

| Step | Event | Result | Detail |
| --- | --- | --- | --- |
| 1 | No standing permission. | DENY | `operator-3 / publish / C-17 / active_window` |
| 2 | Self-approval refused. | DENY | `operator-3 / approve / publish / two_people` |
| 3 | A colleague approves 15 minutes. | ALLOW | `reviewer-2 / approve / publish / two_people` |
| 4 | Publication permitted. | ALLOW | `operator-3 / publish / C-17 / active_window` |
| 5 | At 15 minutes the grant expires. | DENY | `operator-3 / publish / C-17 / active_window` |
| 6 | A second task starts. | ALLOW | `reviewer-2 / approve / publish / two_people` |
| 7 | The new grant is active. | ALLOW | `operator-3 / publish / C-17 / active_window` |
| 8 | Task closed early. | DENY | `operator-3 / publish / C-17 / active_window` |
