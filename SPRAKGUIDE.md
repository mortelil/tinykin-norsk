# Tinykin – forslag til språkguide

Status: **arbeidsversjon 1**. Brukeren har bedt om selvstendig fullføring. Bindende arbeidsvalg og avklarte alternativer står i ARBEIDSVALG.md. Kartlagt 21. desember 2026 mot Steam-bygg 10185644. Oversettingsarbeidet fulgte etter kartleggingen. BEGREPER.md skiller tidligere forslag fra avklarte arbeidsvalg. Tekstfelter og undertekster til video omfattes. Bilder, teksturer, lyd, stemmer, musikk og lydeffekter beholdes uendret. Lokale originaluttrekk ligger utelukkende i den ignorerte mappa `local/`.

## Kildegrunnlag og prioritet

Bruk teksten og scenekonteksten i det installerte bygget som hovedgrunnlag. `local/i2-source.json` beholder alle åtte språk; `local/entries.json` gir engelsk og ID-er. Engelsk er en bearbeidet lokalisering: den engelske oversetteren beskriver at andre oversettere arbeidet fra hans versjon. Fransk er nyttig til å avklare ordspill og betydning, men skal ikke automatisk overstyre den engelske teksten som spilleren møter. [Oversetterens egen prosjektbeskrivelse](https://jasper-marcuss-portfolio-website.webflow.io/works/tinykin).

De offisielle oversetterne fremhever navn, ordspill og referanser som en vesentlig del av spillet. Det taler for bevisste tilpasninger, ikke en regel om å bevare eller oversette absolutt alle navn. [From the Void, Sirius Wolfs artikkel](https://fromthevoid.net/blog/tinykin-chinese).

Eksisterende prosjektguider er lest: `lil-gator/TRANSLATION_GUIDE.md`, `goose/TRANSLATION_GUIDE.md`, `yooka/TRANSLATION_GUIDE.md` og `a-short-hike/TRANSLATION_GUIDE.md`, samt deres CONTRIBUTING.md. Gjenbruk muntlig bokmål, korte handlingsverb, kontekstlesing og streng kodebevaring. Ikke overfør Lil Gators barnestemmer, Gåsas småbokstavregel for oppgaver eller Yookas figurstemmer til Tinykin.

## Premiss – milde innledningsspoilere

Milo/Milodane er arkeolog og forsker fra Aegis. Han undersøker menneskenes opphav med assistenten Nevus. Dette står i `Intro_Cinematic/Sentence1–11`. Han kommer til en verden der et hus har blitt enormt sett fra hans størrelse, og insekter har skapt egne samfunn. Tinykin hjelper ham med å utforske og flytte ting. Spillets offentlige premiss omtaler jorda og et hus hvor tiden synes å ha stoppet i 1991. Ikke behandle markedsføringens forenklede premiss som hele forklaringen på mysteriet. [Offisiell Steam-side](https://store.steampowered.com/app/1599020/Tinykin/).

Romnavn i tekniske ID-er er ikke nødvendigvis navn spilleren ser: LivingRoom_Left, Veranda, Bathroom, Kitchen og Bedroom skal ikke oversettes i ID-ene. Verdenens egennavn omfatter Sanctar, Foliana, Balnea, Ambrose, Celerion og Transidor; Chrysal er knyttet til verkstedet. Bekreft full navneform i den enkelte visning. Offisiell produkttekst nevner også Ridmis maskin og Ardwin-museet. [Utgiverens PlayStation-beskrivelse](https://store.playstation.com/en-gb/concept/10003847).

## Figurer, relasjoner og stemmer

Dette er arbeidsprofiler utledet av tekstene, ikke ferdige dialektinstrukser. Les hele samtalen og betingelsene før oversetting.

- **Milodane/Milo:** Innledningen er kunnskapsrik, nysgjerrig og overbevist. Bruk lett forståelig forskerspråk; ikke gjør ham til et småbarn. Kortnavn og fullt navn kan ha ulike roller og beholdes der kilden skiller dem.
- **Nevus:** Milos assistent, bekreftet i introen. For lite lest materiale til å fastsette en selvstendig stemme; ikke dikt inn væremåte eller relasjon utover dette.
- **Ridmi:** Forklarer hjelpemidler og tinykin, gir retning og arbeider med maskinen. Vennlig, ivrig og forklarende; konkrete instruksjoner uten stiv læreboktone. `Ridmi/Info/*` er en sentral kilde. Mappesegmentet `NPC/Ant` er ikke bevis for art: annen dialog omtaler Ridmi som bombyx.
- **Sikaru:** Brygger og polleninnsamler med sanselig, litt teatralsk språk og tørr humor. Ikke reduser stemmen til en vanlig butikkmeny. Tekstene om moren og bryggeropplæringen er varme. `Sikaru/Post-Kitchen/*` sier at Sikaru har kjent Ridmi siden de var små; ikke gjør dem til nybekjente. Kilden omtaler Ridmis assistenter som slektninger.
- **Mach og Dash:** Konkurranseprat, fart, selvtillit og familiebånd. I det installerte engelske bygget presenterer figuren med intern nøkkel `Sprint` seg som **Dash**. Den offentlige oppdateringsteksten bruker Sprint. Bruk visningsteksten som navnegrunnlag og behold `Sprint` i ID-ene. Mach er Dashs mor; Raykonen omtales som hans andre mor (`DLC Challenges/NPC/Hornet/Mach/Chrysal_Normal11`). Bevar forholdet, uten å skrive det om til en far eller en annen slektning.
- **Legarfald:** Motedesigner med selvbevisst og teatralsk stil i DLC-dialogen. Behold den komiske selvsikkerheten; vurder referansen i navnet før en eventuell tilpasning.
- **Andre innbyggere:** Prestelig høytidelighet, praktisk hverdagsprat og rivalisering skal få ulike rytmer. Ikke gi alle samme «søte» stemme. Solères åpning i Sanctar er for eksempel mer seremoniell enn Ridmis knappeforklaringer.

### Store historiespoilere – kun for oversetteren

`Attic/Ardwin_After-Radio-Broken_*` og `Attic/Ardwin_After-Elipse_*` endrer forståelsen av Ardwin og verdenen. Ardwin omtaler feilslått krymping, skyld, ensomhet og menneskenes skjebne; senere dialog gir håp om Aegis og en vei videre. Ikke gjøre hans selvanklager til en allvitende fortellers bekreftede fakta. Bevar skiftet mellom forvirring, sorg og håp, og ikke røp avsløringen gjennom tidligere titler eller ordvalg. Les slutten sammenhengende ved revisjon av «gud», «skaper» og beslektede termer.

Meneth er en bevisst Warcraft-referanse, forklart av den offisielle kinesiske lokaliseringens redaktør. Bevar oppdagelsesgleden; ikke legg inn forklaringer eller gjør referansen mer åpenbar enn scenen tilsier. [Oversetterens forklaring, med spoilere](https://fromthevoid.net/blog/tinykin-chinese).

## Bokmål, målgruppe og stil

Skriv for både barn som kan lese selv og voksne som oppfatter referansene. Bruk naturlig muntlig bokmål: jeg, du, dere, nå, fram. Foretrekk konkrete verb og korte setninger, men behold faglige ord når de karakteriserer en forsker eller en spesialist. Unngå babyprat og samtidsslang som fort blir gammel. Kildens alvor skal ikke gjøres mer barnslig for å passe den fargerike grafikken.

Bruk «du» til én figur eller spilleren og «dere» til flere. Høflighet uttrykkes normalt med ordvalg, ikke De/Dem. Høytidelig tiltale kan brukes når den inngår i et poeng. Ikke legg inn kjønn ut fra navn eller insektart; bruk eksplisitte relasjoner og kontekst. Behold gjentakelser, nøling, avbrudd og utrop når de bærer stemme eller timing.

Arbeidsnorm: a-former i vanlig muntlig tekst der de faller naturlig (boka, døra), ellers vanlig moderat bokmål. Bruk samme bøying av et etablert spillbegrep gjennom hele prosjektet. Endringer i normen skal gjøres samlet og loggføres.

## Humor og ordspill

Noter først hva vitsen gjør: lydlikhet, allusjon, dobbeltbetydning, misforståelse eller karakterkomikk. Lag en norsk løsning som fyller samme funksjon, og les oppsett og poeng sammen. Ikke oversett referanseord løsrevet fra replikken. Korte norske omformuleringer er tillatt; nye fakta, nye familiemedlemmer eller sterkere vitser er det ikke.

Navneordspill vurderes individuelt. Ridmi spiller på README ifølge de offisielle oversetterne. Arbeidsvalget er å beholde Ridmi; alternativet «Lesmi» er forkastet. Behold kjente referanser der de kan gjenkjennes på norsk; ikke innfør norske kjendiser eller lokale memer uten et særskilt redaksjonelt valg.

## Navn, steder, arter og titler

Spilltittelen **Tinykin** beholdes. Valgt artsbetegnelse er **tinykin** i løpende tekst, med liten forbokstav og ubøyd flertall. Bruk «en tinykin», «flere tinykin»; bestemt flertall er «tinykinene». Ikke kalle dem insekter uten dekning.

Behold person- og stedsegennavn. Oversett beskrivende ledd som verksted, museum og park når de faktisk er del av visningsteksten, og avklar samlet hvordan sammensatte stedsnavn skal behandles. Titler får norsk form og normalt liten forbokstav, men navn som bygger på titler må vurderes særskilt. Bruk norsk genitiv: Milos, Ridmis; apostrof bare der norsk rettskriving krever det.

Farge og funksjon må ikke blandes: rosa tinykin bærer, røde eksploderer, grønne lager stiger, blå leder strøm og gule bygger broer. Dette støttes av `Ridmi/Info/*` og `Ridmi/Hall/Tuto/TinykinIntro4`. Bruk fargenavn som standardbetegnelse; tekniske sprite-navn som `Tiny_Explosiv` skal aldri bli oversatte navn.

## Menyer, oppdrag og knapper

Gjenbruk etablerte prosjektvalg som **Innstillinger**, **Tilbake**, **Avbryt**, **Avslutt**, **Kontroller**, **Håndkontroll**, **Prestasjoner**, **Rulletekst** og **oppdrag** der betydningen passer. Dette er gjenbrukt i Tinykin med konteksttilpasning.

Bruk norsk setningskasus i menyer og beskrivelser. Behold bevisste rop og grafiske versaler der de trengs. Oppdragstitler er korte; oppdragsinstruksjoner bruker handlingsverb. Ikke overfør Gåsas krav om liten forbokstav og manglende punktum til alle Tinykin-felt. Hele setninger får normalt punktum; menyvalg og korte titler normalt ikke.

Skriv «trykk på» og «hold inne». Behold spillets dynamiske knappemerker i stedet for å skrive A, X eller mellomromstasten inn i teksten. Det er nødvendig for ombinding og ulike kontrollere. «Språk» viser **Norsk bokmål**, med intern kode `nb`.

## Tegnsetting, koder og plass

Bruk æøåÆØÅ, norsk tegnsetting og UTF-8. Anførselstegn kan være «…» i vanlig tekst, men rette sitattegn inne i koder må ikke endres. Behold originalens ellipsetegn eller tre prikker; ikke normaliser maskinelt når dette kan påvirke timing.

Behold ID, rekkefølge, tomme felt, referanser og kontrollverdier nøyaktig. Konkrete koder i dette bygget:

- `<input="Jump">`, `<input="SoapBoard">` og tilsvarende: knapp og handling. Navnet er skiftsensitivt.
- `<sprite name="Pollen">`, `<sprite name="Medal_Gold">`: grafikkreferanser, ikke ord som skal oversettes.
- `{[RequiredPollen]}`, `{[time]}`, `{[record]}`: dynamiske parametere.
- `<clue>`, `<npc>`, `<tinygreen>`, `<shake a=0.3 d=2.45>`, `<bounce …>`, `<size=80%>`: stil, animasjon og fremheving.
- `[i2s_PS4]`, `[i2s_Switch]`: plattformvarianter. Hver variant må beholde sin avgrensning og riktig innhold.

Originalen har også åpne effekttagger uten sluttkode. Ikke «reparer» dem til HTML. Behold taggsekvens og attributter; flytting av fremhevet ord krever kontroll av samme effekt og virkeområde. Behold reelle linjeskift og skill dem fra bokstavelige backslash-koder. Bevar også ukjente koder til de er avklart.

Ingen universell tegngrense er bekreftet. Bruk originalens synlige lengde som varsel, ikke som fasit. Test språkvelger, oppdrag, resultattider, museumstekster, lange navn, kontrollmeny og dialog ved 1280×800 og 1920×1080. Test med både tastatur og håndkontroll. Ikke løs plassproblemer ved å fjerne koder eller gjøre teksten uleselig liten.

## Videre kvalitetssikring

Navnepolitikk, tinykin-bøying, kjernebegreper og bokmålsnorm er valgt i ARBEIDSVALG.md innenfor brukerens mandat. Utfordringene og alle ikke-tomme Cut Content-felt inngår. Bruk den uttrukne rekkefølgen og talernøklene i `local/dialogue-order.json`, og kontroller dynamiske/betingede dialoger i spillet; en nummerert nøkkel eller alfabetisk sortering er ikke alene nok. Senere begrepsendringer føres i arbeidsvalg og begrepsliste og kontrolleres på tvers av alle tekstfilene.
