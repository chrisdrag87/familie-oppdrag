# Endringslogg

## 0.3.0
- Ny enhet **Apple TV** (`appletv`, merket «automatisk»). Eksisterende innstillinger får den lagt til ved oppstart.
- **Gratistiden (20 min per dag) kan bare brukes på Apple TV.** Ny innstilling `free_devices` (standard `["appletv"]`). Andre enheter, blant annet PS5, krever opptjent tid (oppdrag, bonus eller sparing).
- `summary` har to nye felt: `free_left_minutes` og `remaining_by_device` (hvor mange minutter som gjenstår per enhet). Gratis brukt på Apple TV trekkes ikke fra det som er igjen til PS5.
- `session/start` avviser med feilkoden `gratis_kun_appletv` når den eneste grunnen er at gratistiden ikke gjelder enheten, ellers `ikke_nok_tid`.
- Barnesiden på kjøkken-iPaden trenger ingen endring: den lister enheter fra innstillingene.
- Tester: 39 (3 nye: `test_gratistid_kun_appletv`, `test_opptjent_tid_gjelder_ps5`, `test_gratis_brukt_pa_appletv_trekker_ikke_fra_ps5`).
- Ny dokumentasjon: `docs/TV.md` og kildekode i `docs/tv/` for hjemskjermen på Isaks LG-TV, som bruker disse reglene.

## 0.1.0-dev (ikke utgitt)
- Regelmotor (`engine.py`): oppdrag, godkjenning, dags- og ukestak for penger, skjermtid-økter, overføring, bokbonus, utbetaling. Hendelseslogg som aldri endres. 22 enhetstester.
- Ikke ferdig ennå: Home Assistant-laget (lagring, tjenester, API, varsler), barnesiden og foreldrepanelet.

## 0.2.1
- Ny PIN-side: stort tastatur med prikker, tilpasset telefon, nettbrett og PC (lys og mørk), tastatur støttes på PC, og PIN velges i to steg første gang.

## 0.2.0
- Isaks side trenger ikke lenger kode. Parkoblingen med engangskode, enhetsnøklene og tjenestene `create_pairing_code`, `create_child_token` og `revoke_child_token` er fjernet, og «Tilkoblede barneenheter» er borte fra Enheter-fanen. Barne-API-et er fortsatt smalt: det kan bare melde oppdrag, starte og stoppe økter, be om sparing og melde bøker, aldri godkjenne eller endre saldo.
- Voksensiden «Oppdrag» har nå PIN (4–8 siffer) i tillegg til Home Assistant-innlogging. Første voksne som åpner siden velger PIN. PIN lagres bare som saltet scrypt-hash. Opplåsingen gjelder per bruker, holdes i minnet (HA-omstart låser igjen) og forlenges av handlinger, ikke av automatisk oppdatering. Den utløper etter 10 minutter uten handlinger. Fem feil PIN-forsøk sperrer alle forsøk i 10 minutter. Knappen «Lås» låser med en gang.
- Alle foreldrekommandoer (godkjenn, bonustid, nullstill, oppdrag) krever opplåst PIN på serveren, ikke bare i panelet. Nye kommandoer: `pin_status`, `pin_setup`, `pin_unlock`, `pin_lock`. Ny tjeneste `familie_oppdrag.reset_pin` (bare administrator) fjerner PIN-en hvis den er glemt.
- Godkjenning fra varsel på telefonen (handlingsknapper) kontrolleres fortsatt med forelder-bruker og krever ikke PIN.
- Gamle enhetsnøkler i lagringen ignoreres og fjernes ved neste lagring.

## 0.1.12
- Nintendo Switch vises som «Stoppes automatisk» på barnesiden (huset låser konsollen når tiden er ute), og teksten under økta og i bunnen er tilpasset. Andre enheter viser fortsatt «Du stopper selv». Cache-nøkkelen for panelet (PANEL_VERSION) er oppdatert, ellers viser nettleseren den gamle barnesiden. «Mamma» er byttet ut med «Stine» i tekstene på barnesiden.

## 0.1.11
- Bonustid fra voksne: kortet «Gi bonustid» i Godkjenn-fanen og tjenesten `familie_oppdrag.grant_bonus` (5–120 min, i steg på 5, valgfri grunn). Kommer i tillegg til dagsmaksen, gjelder bare i dag og vises i historikken. Isaks telefon får varsel hvis den er satt opp. Nytt felt `bonus_minutes` i oppsummeringen.

## 0.1.10
- Ny hendelse `session_warning` (på `familie_oppdrag_event`) når det er 10 minutter igjen av en økt, uavhengig av om barnets telefon er satt opp. Brukes av automasjoner, f.eks. tale på en smarthøyttaler. Alarmlyd for utløpt økt ligger i `frontend/alarm.mp3`, tilgjengelig på `/familie_oppdrag_static/alarm.mp3`.

## 0.1.9
- Rettet: «Gi nytt navn» og «Koble fra» feilet fordi feltet `id` kolliderer med meldings-id i HAs websocket. Feltet heter nå `token_id` i `token_rename` og `token_revoke`.

## 0.1.8
- Tilkoblede enheter kan få nytt navn (knappen «Gi nytt navn» i fanen Enheter), og en ny enhet får navn allerede når koden lages. Ny websocket-kommando `familie_oppdrag/token_rename`.

## 0.1.7
- Panelet «Isak» i HAs sidemeny viser barnesiden inni Home Assistant (iframe-panel fra `/familie_oppdrag_static/barn.html`). Barnesiden er flyttet fra `www/barn/index.html` til `custom_components/familie_oppdrag/frontend/barn.html` slik at HACS installerer den.
- Barnesiden er tilpasset telefon (smal skjerm). «Hjem»-knappen skjules inni HA.

## 0.1.6
- Tidskritiske varsler (iOS «time-sensitive», kommer gjennom fokusmodus) til barnets telefon: 10 minutter igjen av en økt (bare økter lengre enn 10 min), «Tiden er ute» når økten utløper, og «Skjermtiden er tom» når utløpt økt gjør at dagens tid er brukt opp. Stopper barnet selv, fjernes varselet. Nytt valg «Barnets telefon» i innstillingene (f.eks. `mobile_app_isak_sin_iphone`). Utløpte økter eldre enn 5 minutter (HA var nede) gir ikke varsel.

## 0.1.5
- Barnesiden: Isak velger selv hvor lenge med skyveknapp (pluss/minus på 5, hurtigvalg og «Alt»). Regelmotoren godtar alle hele minutter (1–600) så lenge det er nok tid igjen.
- Trykk på et varsel på foreldrenes telefon åpner panelet «Oppdrag» (`url` for iOS, `clickAction` for Android). Handlingsknappene virker som før.

## 0.1.4
- Nullstill: ny hendelse `nullstilt` setter skjermtid, sparing, penger, ventende oppdrag og pågående økt til null. Loggen beholdes. Knapp «Nullstill alt» nederst under Uke i foreldrepanelet (må trykkes to ganger), tjeneste `familie_oppdrag.reset_child` og websocket-kommando `familie_oppdrag/reset`. Kan ikke angres.

## 0.1.3
- Nye sensorer `binary_sensor.<enhet>_godkjent_okt` (Switch, PS5, PC, iPhone): på når enheten har en aktiv, godkjent skjermtidsøkt. Oppdateres umiddelbart ved start/slutt av økt. Brukes av vakt-automasjoner (f.eks. send PS5 i standby uten økt).
- Dokumentert PS5-vakt og foreldremodus (`docs/ENHETER.md`). Automasjonene ligger i HA, ikke i integrasjonen.

## 0.1.2
- Foreldrepanelet oppdaterer ikke lenger skjermen mens du redigerer et oppdrag (skrevet tekst ble borte hver 15. sekund).

## 0.1.1
- Foreldrepanel i HA-sidemenyen («Oppdrag»): godkjenn/avvis oppdrag, sparing og bøker; legg til, rediger, slå av og slett oppdrag; ukesoversikt og utbetalingsmarkering; enheter og engangskode for paring. All tilgang kontrolleres av websocket-kommandoene på serveren.
- Logger mottatte varselhandlinger (hjelper å feilsøke varsel-trykk som ikke kommer fram).

## 0.1.0 (HA-laget)
- HA-laget: config flow, lagring og historikkfil, enhetsnøkler (kun hash lagres), barne-API, foreldre-websocket, tjenester og varsler med godkjenn-knapper. Ikke testet i Home Assistant ennå.
