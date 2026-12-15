![Lindevoort · Tijdelijke rechten](assets/cover.nl.svg)

# Wanneer stopt tijdelijke toegang?

[English](README.md) · [Alle demo’s](https://github.com/oomny-nl/identity-2027/blob/main/README.nl.md)

Een beheerder vraagt vijftien minuten publicatierecht aan. Een collega moet goedkeuren. Bekijk het exacte vervalmoment en sluit een tweede taak al na dertig seconden.

[Bekijk de samenvatting · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-temporary.nl.mp4) · [Lees de stappen](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-temporary.nl.json)

![De stappen van de lokale proef · identity-temporary](walkthrough.nl.gif)

## Zelf uitvoeren

```sh
make demo LANGUAGE=nl
make test
make down
```

Vereist Docker Compose en Make. De eerste build downloadt images en pakketten. Alle scenario’s gebruiken fictieve gegevens.

## Architectuur en grenzen

```mermaid
flowchart LR
    A["Keycloak"] --> B["beoordelaar"] --> C["OPA"] --> D["OpenFGA"] --> E["publicatiecontrole"]
```

OPA controleert aanvraag, beoordelaar en looptijd. OpenFGA toetst begin en einde met een testklok. De handeling controleert het recht, zonder een bestand te publiceren.

Keycloak gebruikt lokale serviceaccounts als testidentiteiten, ook voor menselijke rollen. De democontainer vertrouwt de volledige testrealm.

## Lokale testresultaten

De lokale run leverde 8 geslaagde tests en de volgende uitkomsten op.

```text
01  NEE    Geen permanent recht.
02  NEE    Eigen aanvraag goedkeuren geweigerd.
03  JA     Een collega keurt 15 minuten goed.
04  JA     Publicatie toegestaan.
05  NEE    Precies na 15 minuten vervalt het recht.
06  JA     Een tweede taak begint.
07  JA     Het nieuwe recht is actief.
08  NEE    Taak voortijdig afgesloten.
```

Met `FORMAT=json make demo` krijg je één JSON-regel per stap. Een onverwachte uitkomst stopt de demo. `make down` verwijdert de lokale demo-omgeving.

## Nog niet gevalideerd

Entra PIM for Groups, Azure RBAC, Entra Conditional Access, OpenBao.

IAM 2027 · Trends 3, 4, 6, 7 · [Apache-2.0](LICENSE)
