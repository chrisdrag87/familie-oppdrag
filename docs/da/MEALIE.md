# Aftensmad fra Mealie

[Norsk](../MEALIE.md) · [English](../en/MEALIE.md) · **Dansk**

Planlægger I aftensmaden i [Mealie](https://mealie.io/), kan tavlen vise den, med billede, ingredienser og fremgangsmåde. Tavlen henter kun og ændrer aldrig planen i Mealie. Dage uden aftensmad i Mealie kan I selv vælge på tavlen.

## Det skal I bruge

- Mealie 3.2.0 eller nyere.
- [Mealie-integrationen](https://www.home-assistant.io/integrations/mealie/) sat op i Home Assistant.
- Familietavlen slået til.

## Sæt det op

1. **Lav en nøgle i Mealie:** din profil → **API Tokens**. Kopiér nøglen.
2. **Tilføj integrationen i Home Assistant:** **Indstillinger → Enheder og tjenester → Tilføj integration → Mealie**. Skriv adressen på Mealie, og indsæt nøglen.
3. **Vælg den i Familie-oppdrag:** **Indstillinger → Enheder og tjenester → Familie-oppdrag → tandhjulet → Familietavle → Aftensmad fra Mealie**. Feltet vises kun, når Mealie-integrationen findes.

## Sådan virker det

- **Kun måltider af typen aftensmad** kommer med. Morgenmad, frokost og tilbehør vises ikke.
- Planen hentes 14 dage tilbage og 6 uger frem.
- **Ændringer kan tage et par minutter**, før de vises. Ændrer I kun indholdet i en opskrift, for eksempel et trin, kan det tage op til en halv time.
- Flere retter samme dag vises sammen, og I kan skifte mellem opskrifterne.
- En aftensmad kan være kun tekst, uden opskrift.
- **Dage uden aftensmad i Mealie** viser **Vælg aftensmad**. Tryk på dagen, og vælg som normalt. Valget gemmes kun på tavlen og sendes ikke til Mealie.
- **Dage med aftensmad fra Mealie** skiftes i Mealie.
- **Har I selv valgt, og dagen senere får aftensmad i Mealie,** vises den fra Mealie. Tryk på dagen for at se, hvad I havde valgt. Jeres valg slettes ikke og er tilbage, hvis aftensmaden fjernes i Mealie.
- Hvem der laver mad, og hvornår der skal spises, sætter I på tavlen.
- **Læg varerne på indkøbslisten** virker også for retter fra Mealie.
- **Vores retter** og **Hent opskrift** virker som før. **Vores retter** viser kun jeres egne retter, ikke dem fra Mealie.
- Slår I Mealie fra, gælder kun jeres egen aftensmad. Intet slettes.

## Når noget ikke passer

- **»Kan ikke få forbindelse til Mealie«:** tavlen viser planen, som den sidst blev hentet, med dato eller klokkeslæt, også efter genstart. Se efter, at Mealie kører, og at adressen i integrationen passer.
- **En aftensmad mangler:** se, at den er lagt ind som aftensmad i planen i Mealie.
- **Billedet mangler:** Home Assistant skal kunne nå adressen på Mealie.
- **Slå det fra:** tøm feltet **Aftensmad fra Mealie** under tandhjulet.
