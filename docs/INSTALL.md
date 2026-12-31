# Installasjon

**Norsk** · [Dansk](da/INSTALL.md) · [English](en/INSTALL.md)

Du trenger Home Assistant 2026.8 eller nyere. Fra 2026.11 er Marketplace innebygd, og oppdateringene kommer derfra. På 2026.8 til 2026.10 heter det samme HACS og må installeres først. Prøvd på Home Assistant 2026.12.

## 1. Legg inn integrasjonen

Følg stegene i [README](../README.nb.md#installer).

Uten Marketplace: kopier mappen `custom_components/familie_oppdrag` til `config/custom_components/`, start Home Assistant på nytt, og legg til integrasjonen.

## 2. Velg hvem som er voksne, og sett opp varsler

Åpne **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet**.

| Felt | Eksempel | Hva det gjør |
|---|---|---|
| Hvem barnet kan spørre | `Mamma, Pappa` | Navnene barnet ser på siden sin |
| Foreldre | velg brukere | Bare disse kan godkjenne. Velger du ingen, gjelder administratorene |
| Språk | `Auto` | Språket på sidene, tavla og varslene. Auto følger Home Assistant |
| Varsler til foreldrene | `mobile_app_mammas_telefon` | Hvem som får beskjed når barnet melder noe |

Barnets egen telefon legges inn på barnet, med **tannhjulet** ved barnet: skriv for eksempel `mobile_app_barnets_telefon`. Da får barnet beskjed ti minutter før tiden er ute, og når den er ute.

Prøv det: meld et oppdrag fra barnets side, og godkjenn det fra varselet.

## 3. Velg PIN

Åpne **Foreldre** i sidemenyen. Den første voksne velger PIN-en, som er felles for alle voksne.

## 4. Sett opp auto-stopp

Følg [guiden for konsoller](KONSOLLER.md). Du kan hoppe over dette og gjøre det senere.

## 5. Sett opp familietavla

Følg [guiden for tavla](TAVLA.md), og heng den gjerne opp på et [gammelt nettbrett](NETTBRETT.md).

## 6. Gi barnet siden sin

**På barnets telefon:** installer Home Assistant-appen og logg inn med en egen, vanlig bruker til barnet, ikke en administrator. Siden ligger i menyen under barnets navn.

### Eget nettbrett

Åpne denne adressen i nettleseren på nettbrettet, med adressen til ditt Home Assistant:

```
http://homeassistant.local:8123/familie_oppdrag_static/barn.html
```

Første gang viser nettbrettet en kode. Skriv den inn i Home Assistant, så er det [koblet til](NETTBRETT.md#koble-til-skjermen). Siden virker bare på nettverket hjemme. Med flere barn velger de navnet sitt først. Skal nettbrettet bare tilhøre ett barn, legger du til navnet: `barn.html?barn=Alex`. På iPad kan du legge den på Hjem-skjermen med **Del → Legg til på Hjem-skjerm**.

### Gjennom en egen webserver

Dette trenger du bare hvis barnesiden skal være en del av et dashbord du allerede har på en webserver.

1. Kopier `custom_components/familie_oppdrag/frontend/barn.html`, `skjerm.js`, `sprak.js`, og mappene `sprak` og `tavle`, til webserveren, for eksempel som `/barn/index.html`.
2. Legg [`nginx-barn.conf`](nginx-barn.conf) i server-blokken, og bytt ut adressen. Den slipper bare gjennom det skjermer med nøkkel bruker, og kobles til med kode som andre skjermer.
3. Vil du ha en **Hjem**-knapp tilbake til dashbordet, skriver du adressen i linjen `<meta name="hjem" content="">` øverst i kopien.

Kopien blir ikke oppdatert av Marketplace. Kopier filene på nytt etter hver oppdatering.

## Oppdatere

Oppdater i Marketplace og start Home Assistant på nytt. Regnskapet, oppdragene og PIN-en blir med videre. Fra 0.4 til 0.5 lages det også en kopi i `config/familie_oppdrag/kopi-for-0.5.0`. Ta gjerne en [sikkerhetskopi](BACKUP.md) først.

Last så siden på nytt på telefonen og nettbrettet. [Endringsloggen](../CHANGELOG.nb.md) sier hva som er nytt i hver utgave.

### Fra 0.8.4 eller eldre til 0.8.5

Alt krever nå innlogging, også hjemme. [Hvorfor](../CHANGELOG.nb.md#tryggere-hva-som-er-endret-og-hvorfor).

- **Viser et nettbrett eller en TV en kode?** Den er ikke logget inn i Home Assistant. [Koble den til](NETTBRETT.md#koble-til-skjermen), én gang.
- **Går barnesiden gjennom en egen webserver?** Da virker den ikke før dere har [kopiert filene på nytt](#gjennom-en-egen-webserver), også `skjerm.js`, og byttet nginx-regelen. Legg adressen til webserveren under `trusted_proxies` i Home Assistant.
- **Har dere en Nintendo Switch?** Sett den grensen dere vil ha i appen til Nintendo, hvis dere en gang fjerner skjermen. Vi vet ikke hva den var før en eldre versjon endret den. [Mer om Switch](KONSOLLER.md#nintendo-switch)
- **Oppgaver til de voksne** er av til dere [slår det på](TAVLA.md#oppgaver-til-de-voksne).

### Fra eldre versjoner

**Fra 0.5 til 0.6:** familietavla er av til du slår den på, og språket er norsk til du bytter det.
