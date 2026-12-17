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

Alle 18 lokale tests slaagden. De standaarddemo gaf de volgende uitkomsten.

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

## Weigert de dienst zelf een verlopen token?

Voer `make bao LANGUAGE=nl` uit en daarna `make down`. De client controleert
of beide fictieve rapporten in OpenBao 2.7.3 staan. Na goedkeuring door OPA
en controle door OpenFGA krijgt de gebruiker een niet-verlengbaar token voor
vijf seconden. C-17 is leesbaar en C-18 geeft HTTP 403. Na vijf seconden
geeft ook C-17 HTTP 403. De client trekt een tweede token in voordat de
45 seconden voorbij zijn en controleert de weigering opnieuw.

Dezelfde testclient doet afzonderlijke verzoeken als beheerder en gebruiker.
De server luistert alleen binnen de container en bewaart de gegevens in het
geheugen. Bij afsluiten verdwijnen de server en de tokens. Deze optionele
proef gebruikt het [OpenBao-image](https://github.com/openbao/openbao) onder MPL-2.0.

## Wanneer verdween het groepslidmaatschap in Microsoft Entra?

Bij een aparte proef met PIM for Groups was het account **8,9 seconden na de
eindtijd** nog lid. Na 13,1 seconden was het lidmaatschap verdwenen. Bij eerdere
intrekking zagen we het nog 10,5 seconden na de aanvraag en na 13,6 seconden
was het verdwenen.

## Kon de aanvrager de resourcegroep in Azure echt lezen?

Op 17 december 2026 testten we Azure RBAC apart. Eén persoon bediende twee
accounts. De aanvrager had vooraf geen toegang. Het andere account keurde
de rol Reader op één lege resourcegroep goed. We gebruikten telkens dezelfde
beheer-API. De tijden geven aan wanneer we het antwoord ontvingen, in UTC.

| Proef | In afwachting van goedkeuring | Actief | Eerste weigering na de wijziging |
| --- | --- | --- | --- |
| Verloop om 10:37:49,793 | 403 | 200 om 10:37:38 | 403 om 10:37:51 |
| Intrekking aangevraagd om 10:48:59 | 403 | 200 om 10:48:59 | 403 om 10:49:12 |

De tweede toewijzing zou om 11:08:22,877 aflopen. We trokken het recht op
activering in, herstelden de instelling en verwijderden de groep. Dit zijn
meetmomenten. De vertraging kan variëren. Onafhankelijke menselijke goedkeuring
en het lezen van blobs moeten nog worden getest.

[Bekijk de metingen en beperkingen](https://github.com/oomny-nl/identity-2027/blob/main/PLATFORMS.nl.md)

IAM 2027 · Trends 3, 4, 6, 7 · [Apache-2.0](LICENSE)
