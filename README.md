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

The local run passed 8 tests and produced these decisions.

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

## Untested integrations

Entra PIM for Groups, Azure RBAC, Entra Conditional Access, OpenBao.

IAM 2027 · Trends 3, 4, 6, 7 · [Apache-2.0](LICENSE)
