# Middager fra Mealie

**Norsk** · [English](en/MEALIE.md) · [Dansk](da/MEALIE.md)

Planlegger dere middagene i [Mealie](https://mealie.io/), kan tavla vise dem, med bilde, ingredienser og framgangsmåte. Tavla henter bare, og endrer aldri planen i Mealie. Dager uten middag i Mealie kan dere velge selv på tavla.

## Dette trenger dere

- Mealie 3.2.0 eller nyere.
- [Mealie-integrasjonen](https://www.home-assistant.io/integrations/mealie/) satt opp i Home Assistant.
- Familietavla slått på.

## Sett det opp

1. **Lag en nøkkel i Mealie:** profilen din → **API Tokens**. Kopier nøkkelen.
2. **Legg til integrasjonen i Home Assistant:** **Innstillinger → Enheter og tjenester → Legg til integrasjon → Mealie**. Skriv adressen til Mealie og lim inn nøkkelen.
3. **Velg den i Familie-oppdrag:** **Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla → Middager fra Mealie**. Feltet vises bare når Mealie-integrasjonen finnes.

## Slik virker det

- **Bare måltider av typen middag** tas med. Frokost, lunsj og tilbehør vises ikke.
- Planen hentes 14 dager bakover og 6 uker framover.
- **Endringer kan ta et par minutter** før de vises. Endrer dere bare innholdet i en oppskrift, for eksempel et steg, kan det ta opptil en halv time.
- Flere middager samme dag vises sammen, og dere kan bytte mellom oppskriftene.
- En middag kan være bare tekst, uten oppskrift.
- **Dager uten middag i Mealie** viser **Velg middag**. Trykk på dagen, og velg som vanlig. Valget lagres bare på tavla og sendes ikke til Mealie.
- **Dager med middag fra Mealie** byttes i Mealie.
- **Har dere valgt selv, og dagen senere får middag i Mealie,** vises den fra Mealie. Trykk på dagen for å se hva dere hadde valgt. Valget deres slettes ikke, og er tilbake hvis middagen tas bort i Mealie.
- Hvem som lager maten og når det skal spises, setter dere på tavla.
- **Legg varene på handlelista** virker også for retter fra Mealie.
- **Rettene våre** og **Hent oppskrift** virker som før. **Rettene våre** viser bare deres egne retter, ikke de fra Mealie.
- Slår dere Mealie av, gjelder bare deres egne middager. Ingenting slettes.

## Når noe ikke stemmer

- **«Får ikke kontakt med Mealie»:** tavla viser planen slik den sist ble hentet, med dato eller klokkeslett, også etter omstart. Sjekk at Mealie går, og at adressen i integrasjonen stemmer.
- **En middag mangler:** se at den er lagt som middag i planen i Mealie.
- **Bildet mangler:** Home Assistant må nå adressen til Mealie.
- **Slå det av:** tøm feltet **Middager fra Mealie** under tannhjulet.
