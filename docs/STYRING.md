# Velgeren og Styring

**Norsk** · [English](en/CONTROLS.md)

![Huset i Styring, og ett av rommene](img/styring.png)

Styr lys, varme, musikk og dører fra den samme skjermen som familietavla. Rommene lages av områdene dere alt har i Home Assistant, så det er ingenting å tegne eller sette sammen.

**På denne siden:** [Slå det på](#slå-det-på) · [Hva som blir med](#hva-som-blir-med) · [Hva dere kan styre](#hva-dere-kan-styre) · [Maskinene](#maskinene) · [Velgeren](#velgeren) · [Hvem kan styre?](#hvem-kan-styre) · [Når noe ikke stemmer](#når-noe-ikke-stemmer)

## Slå det på

Styring er av til dere slår det på.

1. **Se over områdene i Home Assistant først:** **Innstillinger → Områder, etiketter og soner**. Ligger en lampe i feil område, havner den i feil rom på tavla også.
2. Åpne **Foreldre → Styring** på tavla, og slå på **Vis Styring**.
3. Trykk **Bytt** nederst til høyre, og velg **Styring**.

| Valg | Hva det gjør | Fra start |
|---|---|---|
| **Tilbake til Velgeren** | Hvor lenge skjermen må stå ubrukt før den går tilbake: aldri, 2, 5, 10 eller 30 minutter | 5 min |
| **Grenser for varme** | Kaldeste og varmeste temperatur som kan velges fra tavla, mellom 5 og 35 grader | 15 til 28 grader |
| **Rommene** | Skjul et rom, slå det sammen med et annet, eller ta med brytere | Alle områder med noe å vise |

## Hva som blir med

- **Alle områder som har noe å vise:** lys, varme, høyttalere, dører, vinduer, låser, porter, gardiner eller en temperatur.
- **Alt ute blir ett rom.** Områder som heter for eksempel Hage, Terrasse eller Balkong, samles under **Ute**.
- **Etasjer:** har alle rommene en etasje i Home Assistant, tegnes huset etasje for etasje.
- **Lysgrupper** vises ikke når alle lysene i gruppa er med hver for seg. Da slipper dere å se det samme to ganger.
- **Temperaturen** er den dere har valgt for området i Home Assistant. Har dere ikke valgt noen, brukes en måler i rommet. Målere i kjøleskap, vann, gulv og datamaskiner regnes ikke.

**Dette vises aldri av seg selv:**

- Det som er skjult eller slått av i Home Assistant.
- Det som ikke har noe område.
- **Brytere.** En bryter kan styre hva som helst. Trykk på rommet under **Foreldre → Styring → Rommene**, og ta med dem som styrer en lampe eller noe annet dere bruker. Da vises de som lys som bare kan slås av og på.
- **TV-er.** De kan tas med i [Hjemmesentral](HJEMMESENTRAL.md).

## Hva dere kan styre

| Side | Hva dere gjør der |
|---|---|
| **Rom** | Ser hele huset. Trykk på et rom for å åpne det |
| **Lys** | Slår av og på, og demper lys som kan dempes. **Slå av alt** slår av alle lysene i huset |
| **Varme** | Stiller temperaturen, innenfor grensene dere har satt |
| **Musikk** | Spiller av, setter på pause, bytter sang og endrer lydstyrken på det som alt er satt i gang. Å velge hva som skal spilles, kommer i 0.9.0 |
| **Dører** | Ser hva som er åpent. Låser og lukker, og kjører gardinene |

En side vises bare når den har noe å vise. Styring følger utseendet på tavla, og er tegnet på hver sin måte i alle fem:

![Styring i Huset, Kjøleskapet, Fargene, Døgnet og Tidslinja](img/styring-utseender.png)

## Maskinene

Vaskemaskin, tørketrommel og oppvaskmaskin vises i rommet de står i: om de går, er ferdige eller står stille.

1. Gå til **Foreldre → Oppdrag → Huset følger med**, og trykk **Legg til**.
2. Velg maskinen, eller smartpluggen den står i.
3. Velg hvem av barna som skal få oppdraget når den er ferdig. Velger dere ingen, vises maskinen bare i Styring.

- **Den må ha et område** i Home Assistant. Ellers vet ikke tavla hvilket rom den står i.
- **Minuttene igjen** vises når maskinen selv oppgir det til Home Assistant. En smartplugg gjør ikke det, og da står det «I gang».
- **Tømt:** trykk på rommet, og så på **Tømt**. Det trengs ingen PIN. Starter noen maskinen på nytt, regnes den også som tømt.

Har dere heller lyst til å vise deres eget dashbord fra Home Assistant når dere trykker Styring? Se [Eget dashbord](EGET-DASHBORD.md).

## Velgeren

![Den delte Velgeren med tre dashbord, og Velgeren i Huset](img/velgeren.png)

Velgeren er siden der dere velger mellom **Familien**, **Styring** og [**Hjemmesentral**](HJEMMESENTRAL.md). Den finnes når minst ett av de to siste er slått på.

- **Bytt** nederst til høyre går alltid til Velgeren.
- **Den kommer tilbake av seg selv** når ingen har brukt skjermen en stund, og når bildene har vært framme.
- **Den foreslår det som passer nå:** Familien om morgenen, og når det er kort tid til neste avtale eller middag. Ellers det dere brukte sist. Rører noen skjermen etter en pause, åpnes forslaget etter ti sekunder.
- **Velg Aldri** under **Tilbake til Velgeren** hvis skjermen skal bli stående der dere forlot den.
- På telefoner går den ikke tilbake av seg selv.

Er Hjemmesentral på, vises dashbordene side om side, med klokka i midten. Har dere bare to, kan dere velge **Som utseendet** under **Foreldre → Hjemmesentral → Velgeren** i stedet.

## Hvem kan styre?

| Hva | Uten PIN | Med PIN |
|---|---|---|
| Lys, varme og musikk | Ja | |
| Låse en dør, lukke en port, kjøre gardiner | Ja | |
| **Låse opp en dør eller åpne en port** | Nei | Hver gang |

> **Bruker andre enn familien skjermen?** Alle som bruker en skjerm med tavla, kan styre lys, varme og musikk når Styring er på. [Les mer om sikkerhet](SIKKERHET.md#styring-og-hjemmesentral).

Tavla kan bare styre det den viser. Skjuler dere et rom, kan det heller ikke styres herfra.

## Når noe ikke stemmer

- **Et rom mangler:** se etter at området har noe i seg, og at det ikke er skjult i Home Assistant eller under **Foreldre → Styring → Rommene**.
- **En lampe mangler:** den har ikke noe område, er skjult, eller er en bryter som må tas med for hånd.
- **En lampe ligger i feil rom:** flytt den i Home Assistant. Tavla følger etter.
- **Rommet viser feil temperatur:** åpne området i Home Assistant, og velg hvilken måler som gjelder.
- **Huset tegnes uten etasjer:** minst ett av rommene mangler etasje i Home Assistant.
- **«Får ikke kontakt med …»:** enheten er uten strøm eller nett. Sjekk den i Home Assistant.
