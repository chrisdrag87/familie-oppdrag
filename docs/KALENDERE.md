# Kalendere

**Norsk** · [English](en/CALENDARS.md)

Alt om kalendere ligger på tavla, under **Foreldre → Kalendere**.

![Valg av kalendere på tavla](img/tavla-kalendere.png)

## Hvilken passer oss?

- **Vil dere endre avtaler både på tavla og på telefonen?** Velg Google. Den virker på både iPhone og Android.
- **Har alle iPhone?** Da er iCloud enklest. Nye avtaler går begge veier, men endringer gjøres på telefonen.
- **Holder det at avtalene står på tavla?** Trykk **Bare på tavla**, så er kalenderen klar.

| Kalender | Fra tavla til telefonen | Fra telefonen til tavla | Oppdateres |
|---|---|---|---|
| [Google](#google-kalender) | Legge til, endre og slette | Alt | Innen et kvarter |
| [iCloud](#icloud) | Bare legge til | Alt | Innen et kvarter |
| Outlook, med [Microsoft Calendar](https://github.com/svrooij/homeassistant-microsoft-calendar) og lese- og skrivetilgang | Legge til, endre og slette. Vi har ikke prøvd den selv | Alt | Innen et kvarter |
| [Bare på tavla](#kalenderen-i-home-assistant) | Nei | Nei | Med en gang |
| [Abonnement (ICS)](#abonnement) | Nei | Kan bare leses | Én gang i døgnet |

Lag gjerne en egen kalender som heter «Familien», og del den med hverandre på telefonene. Da får alle de samme avtalene.

## Kalenderen i Home Assistant

Trykk **Bare på tavla** under **Foreldre → Kalendere**, og gi den et navn. Den slås på av seg selv.

Den virker uten konto og uten nett. Du ser den også i Home Assistant-appen, men ikke i kalenderappen på telefonen.

## Google Kalender

Google krever at du lager din egen nøkkel. Det tar rundt et kvarter, og gjøres én gang. Følg [guiden til Home Assistant](https://www.home-assistant.io/integrations/google/), og pass på dette:

- Velg **lese og skrive** når du blir spurt om tilgang. Ellers kan tavla bare vise avtaler.
- Adressen Google spør etter, er `https://my.home-assistant.io/redirect/oauth`.
- **Publiser appen** i Google Cloud når du er ferdig. Gjør du ikke det, må du logge inn på nytt hver sjuende dag.

## iCloud

1. Logg inn på [account.apple.com](https://account.apple.com), og lag et **appspesifikt passord**. Ikke bruk det vanlige passordet.
2. I Home Assistant: **Legg til integrasjon → CalDAV**.
3. Adressen er `https://caldav.icloud.com/`. Brukernavnet er Apple-kontoen, og passordet er det du nettopp lagde.

Nye avtaler fra tavla kommer på telefonen. Skal en avtale endres eller slettes, må det gjøres i Kalender på telefonen.

## Abonnement

For fotballaget, skolen eller andre som deler en adresse som slutter på `.ics`: **Innstillinger → Enheter og tjenester → Legg til integrasjon → Ekstern kalender**, og lim inn adressen. Slå den på under **Foreldre → Kalendere**. Disse kan bare leses.

## Tavla i kalenderen på telefonen

Skoletider, ferier, røde dager, middager og tømmedager lager tavla selv. Med et abonnement får dere dem i kalenderen på telefonen også. De kan bare leses der.

1. Åpne **Foreldre → Kalendere** på telefonen, og slå på **abonnementet**.
2. Velg hva som skal være med.
3. **iPhone:** trykk **Abonner på iPhone**. Skjer det ingenting, kopierer du lenken. Åpne Kalender, trykk **Kalendere → Legg til kalender → Legg til kalenderabonnement**, og lim den inn.
4. **Android og Google:** kopier lenken, og åpne [calendar.google.com](https://calendar.google.com) på en PC. Trykk **+** ved **Andre kalendere**, velg **Fra nettadresse**, og lim den inn. Den kommer på telefonen etterpå.

- **Adresse utenfra:** Google henter lenken fra internett. Home Assistant må derfor ha en adresse utenfra som begynner på `https`, for eksempel med Home Assistant Cloud. iPhone klarer seg uten, men oppdaterer da bare når den er hjemme.
- **Treghet:** Google bruker ofte et døgn på å vise endringer. Dagens middag passer derfor best på iPhone.
- **Lenken er hemmelig.** Alle som har den, kan se barnas navn og skoletider. Kommer den på avveie, trykker du **Lag ny lenke**, og da slutter den gamle å virke.
- Avtalene fra egne kalendere er ikke med. De ligger på telefonen fra før.

## Skole og ferie ligger alt i kalenderen vår

Det gjør ingenting. Tavla kjenner igjen skole, barnehage, SFO, ferier, planleggingsdager og røde dager, og viser dem bare én gang. Skoletiden fra tavla brukes, for den vet når det er fri. Under **Kalendere** ser dere hva som er skjult.

Tavla skjuler bare det som helt klart er skoletiden, som «Skole», «Alex skole» eller navnet på skolen. «Foreldremøte på skolen» vises alltid. Ingenting slettes i kalenderen deres.

## Hvem gjelder avtalen?

Tavla finner ut av det i denne rekkefølgen:

1. Det som er valgt på tavla. Det lagres som en linje i beskrivelsen, for eksempel «Hvem: Alex, Sam».
2. Hvem som eier kalenderen. Det velger du på personen, under **Foreldre → Familien**.
3. Navn i tittelen, som «Alex: fotball».

Ellers gjelder avtalen hele familien.

## Kalendere som ikke skal vises fullt ut

Gå til **Foreldre → Kalendere**, og velg **Bare «Opptatt»** på jobbkalenderen. Da vises tiden, men ikke tittel, sted eller beskrivelse.

## Når kalenderen ikke gjør som du vil

- **Avtaler mangler:** se om de vises under **Kalender** i sidemenyen til Home Assistant. Gjør de ikke det, ligger feilen i kalenderintegrasjonen.
- **«Ingen av kalenderne kan ta imot nye avtaler»:** du har bare valgt kalendere som kan leses. Legg til en lokal kalender ved siden av.
- **«Denne må endres i kalenderen den kommer fra»:** kalenderen lar ikke Home Assistant endre avtaler. Det gjelder iCloud og abonnement.
- **Avtalen havnet i en annen kalender:** en avtale for én person legges i personens egen kalender, hvis den kan ta imot. Andre avtaler legges i en felles kalender.
