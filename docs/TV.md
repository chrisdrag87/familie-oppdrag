# Hjemskjerm på Isaks TV (LG webOS)

Hjemskjermen på Isaks LG-TV (UJ635V, webOS 3.5, rootet) viser klokke, temperatur, tre lys, skjermtid og gjøremål, og bytter til Apple TV (HDMI 1) eller PS5 (HDMI 2). Den bruker reglene i Familie-oppdrag. Ingen passord eller tokens i denne filen eller i `docs/tv/`.

## Deler
| Del | Hvor | Oppgave |
|---|---|---|
| `docs/tv/index.html` | nginx på CT 110, `/var/www/html/tv/` | Selve TV-siden (ES5, Chromium 38). Bakgrunnen er ett ferdigrendret bilde `base.jpg`; bare tekst og fokusramme ligger oppå, ellers blir TV-en treg. |
| `docs/tv/tv.py` | `/opt/ipad-dash/tv.py` (tjenesten `ipad-dash`) | Henter tilstand fra HA og Familie-oppdrag, starter økter, bytter inngang og sender TV-en hjem når økten er over. |
| `docs/tv/tv-switch.sh` | TV-en, `/home/root/bin/` | Tvungen SSH-kommando. Tillater bare `hdmi1`, `hdmi2` og `home`. |
| `docs/tv/isakhome-watch.sh` | TV-en, `/home/root/bin/` | Holder TV-en på hjemskjermen: sender HDMI, TV-kanaler, LG-hjem, skjermsparer og andre apper tilbake hjem, bortsett fra HDMI-inngangen en pågående økt har åpnet. Sjekker hvert 4. sekund, også etter at TV-en er vekket fra standby. |
| App `com.chris.isakhome` | TV-en | Liten app som peker på `http://<CT 110>/tv/`. Startes etter oppstart og når LG-skjermspareren dukker opp. |

nginx (kun lokalnett): `/tv/api/` går til `http://127.0.0.1:8099/tv/` i `ipad-dash`, `/tv/` er statiske filer. Ruter i `ipad-dash`: `GET /tv/state`, `POST /tv/start`, `POST /tv/light`, `POST /tv/act`.

## Slik fungerer skjermtid på TV-en
1. Isak trykker OK på Apple TV eller PS5. En dialog viser hvor mye tid han har igjen på akkurat den enheten (`remaining_by_device`).
2. Han taster antall minutter med tallene på fjernkontrollen og trykker OK.
3. `POST /tv/start` kaller barne-API-et `session/start` (enhet `appletv` eller `ps5`). Hvis det går bra, svarer siden med en gang, Apple TV vekkes (`remote.turn_on`), og TV-en bytter inngang i bakgrunnen. Hvis ikke vises meldingen fra Familie-oppdrag (for eksempel «Gratistiden kan bare brukes på Apple TV»), og inngangen byttes ikke.
4. `ipad-dash` sjekker hvert 10. sekund om økten fortsatt er aktiv. Når den er ferdig eller stoppet, sendes `home` til TV-en, som åpner hjemskjermen igjen.
5. Varsel 10 min før slutt er ikke koblet til TV-en. Det går som før via `session_warning` og Nest Hub.

Flisen «Gjøremål i dag» åpner en side med alle dagens oppdrag og status (Ledig, Venter på godkjenning, Ferdig). Knappen «Tilbake» eller Tilbake/OK på fjernkontrollen går tilbake.

## Feilsøking
- `/tmp/tvswitch.log` på TV-en viser hver kommando og svaret fra `luna-send`. `/tmp/isakwatch.log` viser når vakten sendte TV-en hjem.
- `luna-send` må ha `< /dev/null` når den kjøres fra den tvungne SSH-kommandoen, ellers skjer ikke launch.

## Kjente begrensninger
- TV-en kan ikke fortelle at en HDMI-inngang har «ingen signal», så skjermspareren avgjøres bare av at LG-appen er i forgrunnen.
- Hvis TV-en slås av midt i en økt, går tiden likevel videre i Familie-oppdrag.
- Sikkerhetskopier etter utlegg 2026-12-17: `index.html.bak-1217b`, `tv.py.bak-1217b` og `bff.py.bak-1217b` på CT 110.

## Hjem-tasten og hendelsesbasert vakt (0.3.1)

- `isakhome-watch.sh` abonnerer paa `getForegroundAppInfo` (webOS sender en linje hver gang forgrunnsappen byttes), saa TV-en sendes hjem naermest umiddelbart. Et sikkerhetsnett sjekker i tillegg hvert 15. sekund.
- Under en aktiv okt finnes `/tmp/isakhdmi` (tillatt inngang). Naar Isak har sett inngangen (`/tmp/isakseen`) og saa forlater den (Hjem-tast, annen app, hjemskjermen), kaller vakten `POST /tv/api/stop`, som avslutter oekten i Familie-oppdrag. Tid som ikke er brukt gaar tilbake, som paa kjokken-iPaden.
- Ny BFF-rute: `POST /tv/stop` (`tv.stop(ha)`).

## TV-sensorer, melding og sikkerhetsnett (MQTT)

- `isakhome-telemetry.sh` sender hvert minutt oppetid, belastning, minnebruk, temperatur, stroemtilstand og forgrunnsapp til `POST /tv/api/telemetry` (CT 110). Serveren publiserer dem via MQTT discovery (enhet "Isak TV": `binary_sensor.isak_tv_pa`, `sensor.isak_tv_oppetid/_minnebruk/_temperatur/_belastning/_app`) med samme innlogging som nettbrett-modulen (`/etc/ipad-dash/mqtt.json` + passordfil). Uten MQTT-oppsett brukes states-APIet som reserve. Ingen melding paa 150 s => TV av.
- Svaret kan inneholde `toast`: naar det er 10 minutter igjen av en okt viser TV-en en melding (`luna-send -a com.webos.app.notificationcenter ... createToast`; uten `-a` gir webOS "Unknown Source").
- `text.isak_tv_melding` (MQTT text-entitet): tekst som skrives der vises paa TV-en (`toast <tekst>` i `tv-switch.sh`; bare A-Z, 0-9 og ` .,!?:-`, aeoeaa erstattes, maks 100 tegn).
- Sikkerhetsnett: staar TV-en paa HDMI uten pagaende okt (sjekkes ved hver telemetrimelding), skrus Apple TV av og TV-en sendes hjem. Fungerer uavhengig av serverens minne (omstart).

## Skolekalender og morgenskjerm (grunnlag)

- HA har en lokal kalender `calendar.skole_isak` ("Skole Isak"): skole 08:15-14:00 (tirsdag 08:15-12:00), Gym hver fredag, og skolefri-dager som heldagshendelser med navn som starter med `SKOLEFRI` og aarsak i beskrivelsen (juleferie, planleggingsdag, vinterferie, paaskeferie, Kristi himmelfart, 17. mai). Skole og Gym er lagt inn i bolker som hopper over fridager, saa det ligger ingen skole eller gym paa skolefri-dager.
- Kilde for datoer: Trondheim kommunes skoleruter 2026/27 (siste skoledag for jul fredag 18. desember, 12:00; foerste skoledag etter jul tirsdag 5. januar; siste skoledag 18. juni 2027). Slutten paa vinter- og paaskeferie er utledet fra uke 8 og uke 12.
- Fargen paa skolefri-dager settes i visningen (roed), ikke i HA-kalenderen.
- TV av/paa: `turnOffScreen`/`turnOnScreen` (luna `com.webos.service.tvpower/power/`) gir tilstandene `ScreenOff`/`Active` og er testet. Ekte standby (strøm av) og vekking derfra er ikke testet. Apple TV `remote.turn_off` slo ikke av TV-en naar den stod paa hjemskjermen.
- Telemetri sendes hvert 5. sekund naar en HDMI-inngang er aktiv (raskere retur til hjem etter paaslaa).

## Morgenskjerm (TV)

- `docs/tv/morgen.py` ligger i `/opt/ipad-dash/` paa CT 110 og leverer `GET /tv/morgen` (data fra `calendar.skole_isak`, `weather.hjem` og Familie-oppdrag) og `POST /tv/morgen_done`. `bff.py` har to ekstra ruter. Forhandsvisning: `/tv/?morgen=1` (viser morgendagens data).
- `docs/tv/index.html` (hjemsiden paa CT 110, `/var/www/html/tv/`) viser morgenskjermen paa skoledager mellom 06:00 og skolestart. OK eller Tilbake paa fjernkontrollen lukker den for resten av dagen.
- Skoleveien: kjort november-mars, ellers gaar/sykler (enkel maanedsregel).
- TV-appen `com.chris.isakhome` (`docs/tv/isakhome-app-index.html`) venter til CT 110 svarer foer den apner siden, saa feilen -106 ikke blir staaende naar TV-en vekkes. Virker fra neste kalde oppstart av appen.
- Vekking fra standby: ikke fullfort. TV-en melder `isWakeOnWifiEnabled: false`, og "av" paa fjernkontrollen satte den ikke i standby i testen.

### Morgenvekking
- `morgen.py` starter en bakgrunnstraad i BFF (`morgen.start(ha)` i `main()`): paa dager med en `Skole`-avtale i `calendar.skole_isak` sendes Wake-on-LAN (5 runder) til TV-ens Wi-Fi-adresse kl. 06:40-08:00, en gang per dag. Krever "Slaa paa via Wi-Fi" under Generelt > Mobile TV On i TV-en (slaatt paa).
- Testet fra PC: TV i ekte standby (ingen ping/SSH) vaknet paa ca. 6 s og viste hjemskjermen.
- Vekkeautomasjonen `automation.isak_vekking_skoledager` hopper naa over dager uten `Skole`-avtale (ferie, fridager).

### Av/paa-knapper (MQTT) og standby
- `tv.py` publiserer to MQTT-knapper: `button.isak_tv_sla_av` (standby) og `button.isak_tv_sla_pa` (Wake-on-LAN). BFF starter MQTT ved oppstart.
- Standby: `luna://com.webos.service.tvpower/power/powerOff` med `{"reason":"remoteKey"}` (kommandoen `off` i `tv-switch.sh` paa TV-en, kjoert i bakgrunnen fordi kallet henger). `machineOff` i sleep-tjenesten gjorde ingenting.
- `automation.isak_sovemodus_fra_fjernkontroll` trykker `isak_tv_sla_av`; `automation.isak_vekking_skoledager` trykker `isak_tv_sla_pa` i 06:40-grenen (etter kalendersjekken).
- Testet 17.12: sovemodus -> TV i standby; 60 s senere vekkeknappen -> TV svarte etter ca. 6 s.
- Den separate vekketraaden i `morgen.py` er ikke lenger startet.
