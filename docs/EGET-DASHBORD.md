# Eget dashbord i Styring

**Norsk** · [English](en/OWN-DASHBOARD.md) · [Dansk](da/EGET-DASHBOARD.md)

Har dere alt et dashbord i Home Assistant som dere liker, kan tavla vise det når dere trykker **Styring**, i stedet for rommene fra Familie-oppdrag. [Hjemmesentral](HJEMMESENTRAL.md) endres ikke.

**Viktig først:** PIN-koden til tavla gjelder ikke i dashbordet deres. Alt den innloggede brukeren har lov til i Home Assistant, også å låse opp en dør eller åpne en port, kan alle som bruker skjermen gjøre.

## Slå det på

1. Slå på Styring under **Foreldre → Styring → Vis Styring**.
2. Åpne **Hva skal Styring vise?**, og velg **Vårt eget dashbord**.
3. Velg dashbordet. Lista er dashbordene i Home Assistant.

Dashbordet lager og endrer dere i Home Assistant som før. Med eget dashbord skjules **Grenser for varme** og **Rommene**. Valgene der beholdes til dere bytter tilbake. Velgeren viser navnet på dashbordet, og tegningene der er bare pynt: de viser ikke lys eller temperatur.

Nederst står navnet på dashbordet, **Last på nytt** og **Bytt**. Trykk i dashbordet teller som bruk av skjermen, så den går ikke tilbake til Velgeren mens dere holder på.

## Innlogging

- **Tavla åpnet fra sidemenyen i Home Assistant** er alt innlogget. Dashbordet vises med en gang.
- **Skjermer som er koblet til med kode** har bare tilgang til tavla. Dashbordet trenger innlogging i Home Assistant, én gang på hver skjerm. Trykk **Logg inn**. Spør Home Assistant om dere vil forbli innlogget, svarer dere ja.

### Lag en egen bruker uten administrator

Bruk ikke din egen bruker på en skjerm i kjøkkenet.

1. Gå til **Innstillinger → Personer** i Home Assistant, og legg til en bruker, for eksempel «Kjøkkenskjermen».
2. La **Administrator** være av.
3. Logg inn med den brukeren på skjermen.

Et dashbord som bare er for administratorer, vises ikke for en slik bruker. Foreldre-siden sier fra når dere velger et slikt.

## Menyen til Home Assistant

Under **Hva skal Styring vise?** kan dere slå på **Skjul menyen til Home Assistant på denne skjermen**. Det gjelder hele Home Assistant i den nettleseren, ikke bare tavla. Slår dere det av, kommer menyen tilbake slik den var.

## I appen til Home Assistant

Der kan ikke dashbordet vises inne i tavla. Trykk **Åpne dashbordet**, så åpnes det i appen. Tilbake til tavla: trykk på menyen øverst til venstre, og velg **Familien**.

## Gamle nettbrett

Home Assistant krever en nyere nettleser enn tavla gjør. **iPad med iOS 12 er prøvd, og der virker ikke eget dashbord.** Bruk vanlig Styring på slike nettbrett. Den og resten av tavla virker som før.

Sier Home Assistant selv at nettleseren er for gammel, viser tavla **Nettbrettet er for gammelt** med en gang. Dere kan velge **Vis vanlig Styring** eller **Prøv likevel**, for noen litt nyere nettlesere klarer det. Kommer dashbordet ikke opp innen 30 sekunder, sier tavla fra og husker det, så dere slipper å vente neste gang. **Prøv igjen** gir et nytt forsøk.

## Når noe ikke stemmer

- **Dashbordet er slettet:** tavla viser vanlig Styring, og Foreldre får beskjed. Velg et annet.
- **Siden for innlogging kommer igjen og igjen:** nettleseren husker ikke innloggingen. Se etter at den ikke er i privat modus.
- **Dashbordet kom ikke opp:** trykk **Prøv igjen**, og se om det virker i en vanlig nettleser på samme skjerm.
