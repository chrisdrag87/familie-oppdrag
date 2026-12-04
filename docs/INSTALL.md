# Installasjon

Krever Home Assistant (testet på HAOS 2026.11) og en liten webserver på lokalnettet til barnesiden (vi bruker nginx i en LXC på Proxmox).

## 1. Integrasjonen
1. Legg til `https://github.com/chrisdrag87/familie-oppdrag` som egendefinert repo i HACS/Marketplace (kategori: integrasjon). Repoet er offentlig.
2. Last ned og restart Home Assistant.
3. Innstillinger → Enheter og tjenester → Legg til integrasjon → «Familie-oppdrag».
4. I valgene: barnets navn, hvilke HA-brukere som er foreldre, og varseltjenester for foreldrenes telefoner (f.eks. `mobile_app_<telefon>`). Foreldrene må ha HA Companion-appen.
5. Sidemenyen får punktet **Oppdrag** (foreldrepanelet).

## 2. Barnesiden
Barnesiden er én HTML-fil (`custom_components/familie_oppdrag/frontend/barn.html`) som virker i gamle Safari (iPad Air 1) og på telefon.
1. Kopier filen til webserveren, f.eks. `/var/www/html/barn/index.html`.
2. Legg `docs/nginx-barn.conf` i server-blokken (bytt IP til din HA). Den slipper bare `/api/familie_oppdrag/barn/` gjennom til HA. Ikke noe annet fra HA skal være nåbart fra barnets enhet.
3. Åpne `http://<server>/barn/` på barnets enhet.

### Barnesiden i Home Assistant (telefon)
Integrasjonen legger selv inn panelet **Isak** i sidemenyen. Det viser samme barneside inni HA, og virker i Companion-appen hjemme og ute (så lenge appen når HA). Barnet må være logget inn i appen med en vanlig (ikke-admin) HA-bruker. Merk at HA ikke kan begrense en bruker til bestemte enheter. Koble telefonen med en engangskode (punkt 3 under), som for iPaden.

## 3. Koble barnets enhet
1. Foreldrepanelet → **Enheter** → *Lag ny kode* (6 siffer, 10 min, brukes én gang).
2. Skriv koden inn på barnets enhet. Enheten får en egen nøkkel som lagres bare der. HA lagrer bare en hash.
3. Mistet enhet: *Koble fra* i samme fane.

## 4. Valgfritt: eksisterende iPad-dashbord
`docs/ipad-meny-isak.sh` legger en «Isak»-fane i et eksisterende ES5-dashbord og lager sikkerhetskopier (`.bak`) først. Kjør den på webserveren.

## Ekstern tilgang
Ikke åpne Home Assistant direkte mot internett for dette. Foreldre godkjenner via Companion-appen (Nabu Casa eller VPN som du allerede bruker). Barnesiden skal bare nås på lokalnettet.
