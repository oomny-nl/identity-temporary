![Lindevoort · Temporary privileges](assets/cover.en.svg)

# When does temporary access end?

[Nederlands](README.nl.md) · [All demos](https://github.com/oomny-nl/identity-2027)

An operator requests 15 minutes to publish. A second person must approve. Watch the exact expiry boundary, then close a second task after 30 seconds.

[Watch the summary · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-temporary.en.mp4) · [Read the transcript](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-temporary.en.json)

![Local outcomes in order · identity-temporary](walkthrough.en.gif)

## Run the case

```sh
make demo
make test
make down
```

Requires Docker Compose and Make. The first build downloads images and packages. Every case uses synthetic data.

## Architecture and limits

```mermaid
flowchart LR
    A["Keycloak"] --> B["reviewer"] --> C["OPA"] --> D["OpenFGA"] --> E["publish check"]
```

OPA checks the request, reviewer and duration. OpenFGA evaluates the start and end against an injected clock. The operation tests permission and does not publish a file.

Keycloak service accounts stand in for the actors, including people. The demo container is trusted with the entire disposable realm.

## Local test results

The local run passed 18 tests. The standard demo produced these decisions.

```text
01  DENY   No standing permission.
02  DENY   Self-approval refused.
03  ALLOW  A colleague approves 15 minutes.
04  ALLOW  Publication permitted.
05  DENY   At 15 minutes the grant expires.
06  ALLOW  A second task starts.
07  ALLOW  The new grant is active.
08  DENY   Task closed early.
```

Use `FORMAT=json make demo` for one JSON record per step. Unexpected outcomes stop the demo. `make down` removes the disposable lab.

## Does the service itself refuse an expired token?

Run `make bao`, then `make down`. The client checks that both synthetic reports
exist in an in-memory OpenBao 2.7.3 server. After approval in OPA and a check
in OpenFGA, it issues a non-renewable token that can read C-17 for five seconds.
C-18 returns HTTP 403. Once the token expires, C-17 also returns HTTP 403.
The client revokes a second token before its 45 seconds are up and checks the
refusal again. This test uses real elapsed time.

The test harness administers the server and acts as the caller in separate
requests. It binds only to container loopback. The server and credentials
disappear when the container exits. The optional target uses the upstream
[OpenBao image](https://github.com/openbao/openbao) under MPL-2.0.

## When did Microsoft Entra remove the group membership?

In a separate PIM for Groups test, the account was still a member **8.9 seconds
after expiry**. At 13.1 seconds it was gone. When we requested early removal,
the account was still a member after 10.5 seconds and gone after 13.6 seconds.

## Could the requester actually read an Azure resource group?

On 17 December 2026 we tested Azure RBAC separately. One person operated two
accounts. The requester had no standing access. The other account approved
Reader on one empty resource group. We checked the same management API after
each change. Times are UTC and show when we received the response.

| Test | Pending approval | Active | First refusal after the change |
| --- | --- | --- | --- |
| Timed expiry at 10:37:49.793 | 403 | 200 at 10:37:38 | 403 at 10:37:51 |
| Early removal requested at 10:48:59 | 403 | 200 at 10:48:59 | 403 at 10:49:12 |

The second grant was due to expire at 11:08:22.877. We removed eligibility,
restored the test policy and deleted the group. These are sample times, not
latency guarantees. Independent human review and blob access remain untested.

[See the measurements and limitations](https://github.com/oomny-nl/identity-2027/blob/main/PLATFORMS.md)

IAM 2027 · Trends 3, 4, 6, 7 · [Apache-2.0](LICENSE)
