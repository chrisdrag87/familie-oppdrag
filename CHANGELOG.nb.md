# Endringer

**Norsk** · [English](CHANGELOG.md)

## 0.8.3

- **Værmeldingen med ett trykk.** Trykk på været på forsiden. Tavla sier om dere bør ta med regntøy, og viser været til hver avtale. **Time for time** viser temperatur og nedbør, og dagene framover.
- **Kalenderen som dag, uke eller måned.** Bytt med knappene øverst. Hver skjerm husker sitt valg. Dagen viser alle side om side, og måneden har en prikk til hver som skal noe.
- **Plan for en hel måned.** Barnehagen gir gjerne ut én plan for måneden. Nå kan den legges inn under **Foreldre → Planer**, for denne eller neste måned, på samme måte som ukeplanen.
- **Styring av huset.** Slå det på under **Foreldre → Styring**. Tavla lager rommene selv, av områdene i Home Assistant: lys, varme, musikk og dører, tegnet i stilen til hvert utseende. Det dere har skjult i Home Assistant, vises ikke. Å låse opp en dør eller åpne en port krever PIN.
- **Hjemmesentral, et dashbord for de voksne.** Klokke, vær, strøm, musikk, dører og alle rommene på én skjerm. Sett det opp under **Foreldre → Hjemmesentral**. Tavla sjekker først at tingene ligger i riktig område, og spør så om den skal fylle ut selv eller om dere vil velge alt. Fyller den ut selv, ser dere hva som er utelatt, og hvorfor. Alt kan endres etterpå. Dere kan kreve PIN for å åpne det, slå det av på enkelte skjermer, og ta med kameraer. Kamerabildene vises bare på skjermer som er logget inn i Home Assistant.
- **Tømmedager fra RIR.** Bor dere i Molde, Hustadvika, Aukra, Gjemnes eller Rauma, kan dere nå søke opp adressen under **Foreldre → Buss, post og avfall**. Takk til @knutiv4r for forslaget og den grundige beskrivelsen ([#1](https://github.com/chrisdrag87/familie-oppdrag/issues/1)).
- **Velgeren.** «Bytt» nederst til høyre går mellom Familien, Styring og Hjemmesentral. Er skjermen ikke i bruk, går den tilbake til Velgeren av seg selv, og foreslår det som passer nå.
- **Roligere Foreldre-fane.** Den åpner med en oversikt i tre grupper, og viser kort hva som er satt opp. **Kom i gang** tar ett steg om gangen, og fire steg er nok. Inne på hver del er det viktigste åpent, og resten er foldet sammen til dere trenger det.
- **Klar til i morgen?** Fra kl. 18 viser forsiden hva som mangler til neste dag: sjåfør, middag, ting i sekken og søpla som skal ut. Et trykk åpner lista, og der ordner dere alt på ett sted.
- Nedtellingen «Dere må gå» ligger ikke lenger over knappene i Velgeren.
- Mangler det telefoner for varsler, viser tavla hele veien til innstillingen i Home Assistant.

## 0.8.2

- **Ukeplanen fra skolen.** Legg inn ukeplanen som PDF eller bilde under **Foreldre → Ukeplaner**, for denne uka, neste uke eller hver uke. Barna åpner den med ett trykk på forsiden, i kalenderen eller på sin egen side. [Slik virker det](docs/TAVLA.md#ukeplaner)
- **Ukenummeret** står nå på forsiden i alle utseendene. I kalenderen står det øverst, som før.
- I Kjøleskapet lå «Heng opp en tegning» litt oppå tegningen på eldre iPader. Det er rettet.

## 0.8.1

- Når dere har hentet en oppskrift og valgt dag på telefonen, kunne knappen **Legg den til søndag** ligge skjult bak knappene nederst. Nå blas det fram til den.
- Byttet dere språk tilbake til norsk mens tavla sto åpen, ble ukedager og måneder stående på det forrige språket.
- Forsiden får plass på ett nettbrett uten å bla, i alle utseendene når dere er fire i familien. Før lå de nederste beskjedene gjemt under fanene i Huset, Døgnet og Tidslinja.
- Knappen **Legg til** under **Husk og beskjeder** stikker ikke lenger utenfor kortet på telefonen.

## 0.8.0

Den største utgaven så langt. Tavla hjelper dere nå med å rekke ting: hvem som kjører, når dere må gå, og hvor lang tid turen tar. Oppskrifter havner rett på middagen, og oppdrag dukker opp av seg selv når maskinen er ferdig.

**Oppdaterer du fra en eldre utgave?** Les [Når dere oppdaterer](#når-dere-oppdaterer-til-080) nederst.

### Kalender og turer

- **Hvem kjører?** Velg sjåfør på en avtale, for én dag eller hver uke. En rød bil med spørsmålstegn viser at ingen har sagt ja. Kvelden før får foreldrene spørsmål på telefonen, med knappen **Jeg kjører**. De får også beskjed når noen må være to steder samtidig. [Slik virker det](docs/TURER.md#hvem-kjører)
- **Ut døra.** Tavla teller ned når dere må gå, og viser hva som skal være med. Det gjelder skolen også, og den sier fra om nedbør. Et lys kan blinke, og en høyttaler kan si det. [Slik virker det](docs/TURER.md#når-dere-må-gå)
- **Adresse og reisetid.** Få forslag mens du skriver adressen, og se med en gang hvor lang tid turen tar med bil, buss, sykkel eller til fots. Med buss ser dere hvilken avgang dere må ta. [Slik virker det](docs/TURER.md#adresse-og-reisetid)
- **Fra der telefonen er.** Er du på jobb før en avtale, kan tavla regne fra der du er, og si fra når du må dra. Varselet åpner veibeskrivelsen i Apple Kart, Google Maps eller Waze. Av til dere slår det på. [Slik virker det](docs/TURER.md#fra-der-telefonen-er)
- **Barn med to hjem.** Velg annenhver uke eller annenhver helg, hvilken dag dere bytter, og unntak for ferier. Tavla viser når barnet kommer. [Slik virker det](docs/TAVLA.md#barn-med-to-hjem)
- **Posten.** Se hvilke dager posten kommer. Dagene hentes i Norge, Sverige og Finland, og andre steder velger dere dem selv. [Slik virker det](docs/TAVLA.md#posten)
- **Merkedager** som julaften, nyttårsaften, morsdag og farsdag står i kalenderen. Kan slås av.
- **Nedtellinger** til ferier kan fjernes én og én, eller slås av. En bursdag som har vært, teller ned til neste år.
- **Private kalendere.** Dere velger tydeligere om en kalender skal vises, bare vise «Opptatt», eller være skjult.

### Middag og handleliste

- **Oppskrifter.** Lim inn lenken fra for eksempel Matprat, Godt, Meny eller Oda, eller lim inn teksten. Velg antall porsjoner, og lag maten ett steg om gangen i stor skrift, med klokke. [Slik virker det](docs/TAVLA.md#oppskrifter)
- **Varsel til den som lager mat.** Tavla vet hvor lang tid retten tar, og når dere spiser. Derfor kan den si når maten må i gang. Av til dere slår det på. [Slik virker det](docs/TAVLA.md#varsel-til-den-som-lager-mat)
- **Middag til en annen tid.** Flytt middagen én dag, eller fast på en ukedag. Tidslinja viser hvem som er opptatt når. [Slik virker det](docs/TAVLA.md#middag-til-en-annen-tid)
- **Varene følger middagen.** Bytter dere middag eller tar den bort, kan varene bli med ut av handlelista. Det dere har skrevet selv, blir stående.
- **Tøm lista** med ett trykk og PIN-koden til foreldrene.
- **Bedre handleliste.** Flere varer havner i riktig hylle, og mengder fra oppskrifter rundes av til noe som kan kjøpes.

### Barn og oppdrag

- **Huset følger med.** Oppdraget dukker opp av seg selv når oppvaskmaskinen, vaskemaskinen eller tørketrommelen er ferdig, når dunkene skal ut, når posten skal hentes, eller når en annen sensor sier fra. Uten sensor legger dere det ut selv med to trykk. Den som er først, får det. [Slik virker det](docs/TAVLA.md#huset-følger-med)
- **Spør foreldrene først.** Vil dere bestemme selv om oppdraget skal ut, får dere et varsel med **Legg ut** og **Ikke nå**.
- **Bilde av oppdraget**, hvis dere vil. Av fra før, og slås på for ett oppdrag om gangen. Bildet kan tas på tavla, kommer i varselet, og slettes når dere har svart. [Slik virker det](docs/TAVLA.md#bilde-av-oppdraget)

### Varsler

- **Hver sin telefon.** Velg telefon til hver person, så går varslene til den de gjelder.
- **Varsel når dere må gå**, med knappene **Vi har gått** og **Veibeskrivelse**. Av til dere slår det på. [Slik virker det](docs/TURER.md#varsel-på-telefonen)

### Utseende

- **Nytt utseende: Kjøleskapet.** Dagen som lapper, bilder og bokstavmagneter på kjøleskapsdøra. Det gjelder også barnas sider og foreldresiden. [Se utseendene](docs/UTSEENDER.md)

### Rettet

- Vinduene hopper ikke lenger til toppen når dere trykker på noe langt nede.
- Mens Home Assistant starter, står det en vanlig beskjed i stedet for en teknisk feil, og det dere skrev, blir sendt når den er klar.
- Ferie i familiens egen kalender og skoleferien samme dag vises bare én gang, også når de heter noe forskjellig for hvert barn.
- Avtaler fra tavla havner aldri i en kalender som bare viser «Opptatt».

### Til egne automasjoner

- Hendelsene `familie_oppdrag_ut_dora` og `familie_oppdrag_huset`, og handlingen `familie_oppdrag.chore_ready`. [Eksempler](docs/TAVLA.md#huset-følger-med)

### Når noe ikke virker

- **Feilrapport.** Last ned diagnostikk fra integrasjonen, og legg den ved når du [melder fra](https://github.com/chrisdrag87/familie-oppdrag/issues/new/choose). Vår del har bare antall og valg, ikke navn, adresser eller avtaler.

### Når dere oppdaterer til 0.8.0

- Alt dere har lagt inn, blir med videre. Ta likevel en [sikkerhetskopi](docs/BACKUP.md) først, slik dere bør før alle oppdateringer.
- **Nytt fra start:** merkedagene i kalenderen, og adresseforslag og reisetid. Når dere skriver en adresse eller åpner en avtale med adresse, slås den opp hos Entur eller Transitous, og ruta regnes ut av FOSSGIS. Det kan slås av under **Foreldre → Ut døra**. [Se hva som sendes](docs/SIKKERHET.md#hva-som-hentes-fra-nettet)
- **Av til dere slår det på:** alle nye varsler, posisjon fra telefonen, og bilde av oppdrag.
- **Endres ikke hos dere:** hvem som må logge inn, vakten på skjermene og utseendet. Bare nye oppsett får tavla åpen uten innlogging på nettverket hjemme, og vakten av fra start. [Les om sikkerheten](docs/SIKKERHET.md#familietavla)
- Laster dere ned igjen en eldre utgave enn 0.8.0, kan det hende Marketplace ikke finner filen. Hent den i så fall fra [siden med utgaver](https://github.com/chrisdrag87/familie-oppdrag/releases).
- Varslene er prøvd på en ekte iPhone. På Android er de laget etter veiledningen til Home Assistant-appen, men ikke prøvd på en ekte telefon ennå. Si gjerne fra hvordan det går.

## 0.7.0

- **Nytt utseende på barnas sider og foreldresiden**, med de samme [fire utseendene](docs/UTSEENDER.md#barnas-sider-og-foreldresiden) som tavla. Barnet kan velge sitt eget.
- **Barnets side:** det som kan gjøres nå, står øverst, og det som venter eller er gjort, er samlet under. Dyr, tegninger til oppdrag og skjermer, og en stor nedtelling når skjermtiden går. På telefon ligger fanene nederst.
- **Foreldresiden:** det som venter, står først, bonustid gis med ett trykk, og oppdragene er en ryddig liste.
- **Dansk** på alle sider, varsler og innstillinger, med dansk [forside](README.da.md), [installasjonsguide](docs/da/INSTALL.md) og [demo](https://chrisdrag87.github.io/familie-oppdrag/?lang=da).
- **Danske helligdager** er innebygd, så barnehage og skole forsvinner av seg selv de dagene.
- **Handlelista** kjenner igjen vanlige danske varer og setter dem i riktig avdeling.
- Beløp i andre kroner enn norske vises kortere på barnets side: «15 / 20 kr».
- Tekstene på tavla sier Marketplace i stedet for HACS.
- **Oppgradering:** språket er det samme som før. Bruker dere ikke tavla, ser barnas sider og foreldresiden også ut som før, til dere velger et utseende under **Foreldre → Utseende**.

## 0.6.0

- **Familietavla.** Én side for hele familien med faner for i dag, kalender, middag, handleliste, oppdrag og foreldre. Fire utseender. [Kom i gang](docs/TAVLA.md).
- **Kalender:** Google, iCloud, lokal eller abonnement. Skriv avtalen som en setning, og legg til adresse og beskrivelse.
- **Middag og handleliste** som henger sammen, sortert etter avdeling.
- **Buss og avfall:** neste avgang med når dere må gå, og tømmedager med varsel kvelden før.
- **Barnehage, skole og SFO** for hvert barn. Ferier rett fra skoleruta, også neste skoleår. Skolen forsvinner på fridager og røde dager.
- **Kom i gang** på tavla viser stegene ett for ett. Kalendere velges også der.
- **Ingenting står to ganger**, selv om skole og ferier alt ligger i Google eller iCloud.
- **Tavla i kalenderen på telefonen:** abonner på skoletider, fridager, middager og tømmedager.
- **Beskjeder** til tavla og telefonen, med svar rett fra varselet. Ny handling: `familie_oppdrag.send_message`.
- **Bilder** når ingen bruker tavla, og mørk skjerm om natta.
- **Virker i vanlig nettleser** på gamle nettbrett, på adressen `/tavla`. Kan åpnes uten innlogging hjemme hvis du velger det.
- **Engelsk** på alle sider, varsler og innstillinger, med valuta og klokke fra Home Assistant. Flere språk kan legges til med én fil.
- **[Demo i nettleseren](https://chrisdrag87.github.io/familie-oppdrag/)**, så alle kan prøve uten å installere.
- Veiledning på norsk og engelsk, med egne sider for tavla, kalendere og nettbrett.
- **Oppgradering:** tavla er av til du slår den på, og språket er norsk til du bytter det. Alt annet er som før.

## 0.5.0

- **Flere barn.** Hvert barn har egne oppdrag, penger, regler, historikk, sensorer og side i menyen.
- **Skjermtid er valgfritt** for hvert barn, og kan slås av og på senere.
- **Auto-stopp uten automasjoner.** Legg til Nintendo Switch, PlayStation 5 og 4, Xbox, Apple TV, TV eller andre skjermer, så stopper integrasjonen dem når tiden er ute. Med vakt, bryter for voksne og varsel hvis noe ikke stopper.
- Ny [guide](docs/KONSOLLER.md) for å få konsollene inn i Home Assistant.
- Økter avsluttes på sekundet.
- De voksnes side heter nå **Foreldre** i menyen.
- På et felles nettbrett velger barnet navnet sitt først.
- Hendelsen `familie_oppdrag_event` har feltene `child` og `child_id`, og handlingene for bonustid, utbetaling og nullstilling har feltet `child`.
- Rettet: **Slett** på et oppdrag virket ikke.
- Krever Home Assistant 2026.8 eller nyere.
- Oppsett fra 0.4 flyttes automatisk. Sensorene beholder navnene sine, og egne automasjoner virker som før. Det går ikke an å gå tilbake til 0.4 uten en sikkerhetskopi.

## 0.4.1

- **Sikkerhet:** barnets API krever innlogging når det brukes utenfra. Hjemme er alt som før.
- Barnets side i Home Assistant-appen virker fortsatt utenfra, med barnets egen innlogging.

## 0.4.0

- **Reglene endres nå i innstillingene:** gratistid, dagsmaks, penger, bokbonus, sparing, helg og enheter.
- Du velger hvilke skjermer barnet bruker, og hvilke huset stopper. Før var dette låst i koden.
- Du velger navnene på de voksne barnet kan spørre. Uten navn står det «en voksen».
- Barnets side får adresse etter barnets navn, for eksempel `/alex`.
- Oppsettet finnes på engelsk.
- Eget ikon.
- «Hjem»-knappen på en kopi av barnesiden er av fra start, og slås på med `<meta name="hjem">`.
- Ny dokumentasjon med bilder, og `tools/demo.py` for å prøve sidene uten Home Assistant.
- Oppsett fra tidligere utgaver beholder reglene og enhetene sine.

## 0.3.0

- Apple TV er med som skjerm.
- Gratistiden kan begrenses til noen av skjermene.

## 0.2.0

- Barnets side trenger ikke lenger kode.
- De voksnes side har PIN, som kontrolleres på serveren.

## 0.1.0

- Første utgave: oppdrag, godkjenning fra varsel, skjermtid, sparing, bokbonus, ukepenger og bonustid.
