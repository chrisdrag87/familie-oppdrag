# Eget dashboard i Styring

[Norsk](../EGET-DASHBORD.md) · [English](../en/OWN-DASHBOARD.md) · **Dansk**

Har I allerede et dashboard i Home Assistant, som I kan lide, kan tavlen vise det, når I trykker **Styring**, i stedet for rummene fra Familie-oppdrag. Hjemmecentralen ændres ikke.

**Vigtigt først:** Tavlens PIN-kode gælder ikke inde i jeres dashboard. Alle, der bruger skærmen, kan gøre alt, hvad den bruger, der er logget ind, må i Home Assistant, også låse en dør op eller åbne en port.

## Slå det til

1. Slå Styring til under **Forældre → Styring → Vis Styring**.
2. Åbn **Hvad skal Styring vise?**, og vælg **Vores eget dashboard**.
3. Vælg dashboardet. Listen er jeres dashboards i Home Assistant.

Dashboardet laver og retter I i Home Assistant som før. Med eget dashboard skjules **Grænser for varme** og **Rummene**. Valgene dér gemmes, indtil I skifter tilbage. Vælgeren viser navnet på dashboardet, og tegningerne dér er kun pynt: de viser ikke lys eller temperatur.

Nederst står navnet på dashboardet, **Genindlæs** og **Skift**. Tryk i dashboardet tæller som brug af skærmen, så den går ikke tilbage til Vælgeren, mens I er i gang.

## Login

- **Tavlen åbnet fra sidemenuen i Home Assistant** er allerede logget ind. Dashboardet vises med det samme.
- **Skærme, der er tilsluttet med en kode**, har kun adgang til tavlen. Dashboardet kræver login i Home Assistant, én gang på hver skærm. Tryk **Log ind**. Spørger Home Assistant, om I vil forblive logget ind, så svar ja.

### Lav en særskilt bruger uden administrator

Brug ikke din egen bruger på en skærm i køkkenet.

1. Gå til **Indstillinger → Personer** i Home Assistant, og tilføj en bruger, for eksempel »Køkkenskærmen«.
2. Lad **Administrator** være slået fra.
3. Log ind med den bruger på skærmen.

Et dashboard, der kun er for administratorer, vises ikke for sådan en bruger. Forældresiden siger til, når I vælger et.

## Home Assistants menu

Under **Hvad skal Styring vise?** kan I slå **Skjul Home Assistants menu på denne skærm** til. Det gælder hele Home Assistant i den browser, ikke kun tavlen. Slår I det fra, kommer menuen tilbage, som den var.

## I Home Assistant-appen

Dér kan dashboardet ikke vises inde i tavlen. Tryk **Åbn dashboardet**, så åbnes det i appen. Tilbage til tavlen: tryk på menuen øverst til venstre, og vælg **Familien**.

## Gamle tablets

Home Assistant kræver en nyere browser, end tavlen gør. **iPad med iOS 12 er prøvet, og dér virker jeres eget dashboard ikke.** Brug den almindelige Styring på sådanne tablets. Den og resten af tavlen virker som før.

Siger Home Assistant selv, at browseren er for gammel, viser tavlen **Tabletten er for gammel** med det samme. I kan vælge **Vis almindelig Styring** eller **Prøv alligevel**, for nogle lidt nyere browsere klarer det. Kommer dashboardet ikke frem inden for 30 sekunder, siger tavlen til og husker det, så I slipper for at vente næste gang. **Prøv igen** giver et nyt forsøg.

## Når noget ikke passer

- **Dashboardet er slettet:** tavlen viser den almindelige Styring, og Forældre får besked. Vælg et andet.
- **Loginsiden kommer igen og igen:** browseren husker ikke loginnet. Se efter, at den ikke er i privat tilstand.
- **Dashboardet kom ikke frem:** tryk **Prøv igen**, og se, om det virker i en almindelig browser på samme skærm.
