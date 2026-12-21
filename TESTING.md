# Testgrunnlag og regresjonskontroll

Denne oversikten oppsummerer testene som ble dokumentert for Tinykin-pakken **0.1.0** den **21. desember 2026**. Historiske resultater er ikke nye testkjøringer eller garanti for andre spillbygg. Fremgangsmåte og kodeoversikt står i [VEDLIKEHOLD.md](VEDLIKEHOLD.md).

## Dokumenterte resultater

- **Tekststruktur:** Alle 3455 ikke-tomme teksttermer hadde norske verdier. ID-er, kontrollkoder og linjeskift besto validering. Ressursreferanser og tomme kildefelt ble håndtert separat.
- **Innlasting:** Den avsluttende `final-text-package`-prøven sammenlignet alle 3455 innlastede norske verdier med pakken og kontrollerte at de åtte originalspråkene var uendret. DLL, tekstfil og byggmetadata samsvarte med pakkepayloaden.
- **Språkvalg:** Ni språk, norsk label/flaggreferanse, språkbytte og gjenoppretting av norsk ved oppstart ble kontrollert i isolerte prøver. Den tidlige oppstartsfeilen med Bootstrap ble rettet før sluttprøven.
- **Installering og fjerning:** Isolert installasjon, avinstallasjon og reinstallasjon bevarte andre testtillegg. Uten språktillegget ble engelsk brukt som reserve. Egne syntetiske installerprøver dekker blant annet endrede brukerfiler, feil spillhash og skadet payload.
- **Norske tegn og layout:** æøåÆØÅ ble kontrollert i fontdata og i faktisk tekstvisning. Utvalgte menyer, lange dialoger, museumsnavn og tidsparametere ble prøvd. Senere scenestikkprøver besøkte hallen, Sanctar og Balnea med lastet spillverden og enkelte naturlig utløste dialoger.
- **Transidor:** Den norske lastetittelens bindestrek ble visuelt sammenlignet før og etter rettingen ved 1280×800. Et publisert bilde finnes i [README-en](README.md#skjermbilder).
- **Kreditering:** Norsk → engelsk → norsk ble prøvd i Credits-scenen. Bare det avgrensede bindeordet ble endret; navn og CRLF var bevart.
- **Videoundertekster:** Ressurs- og kodekontroll bekreftet at introens 11 undertekst-ID-er hentes gjennom I2 og har norske verdier. Selve videoavspillingen med norsk tekst ble ikke visuelt kontrollert i disse prøvene.
- **Bygg:** To lokale kompileringer ga identiske `TinykinNorsk.dll`, `nb.tsv` og `build.txt`. Dette er ikke en påstand om byteidentiske GUI-arkiver.
- **Originaler:** Avsluttende kontroll av de 183 undersøkte Steam-filene viste ingen endring fra kontrollgrunnlaget.

Kjøretidsprøvene brukte en separat Windows-spillkopi, egne profiler og Wine/DXVK-komponenter fra Proton. Dette var ikke en full gjennomspilling eller en full test av vanlig Steam-oppstart, SteamOS, fysisk håndkontroll og flere Steam-kontoer. Tidlige introprøver viste svart bakgrunn; de skal ikke regnes som visuell godkjenning av videobildet. Senere scenestikkprøver og fulltekstsammenligning gir andre, avgrensede typer belegg.

## Hva som bør kontrolleres ved nye endringer

1. Kjør tekstvalidering mot riktig originaluttrekk og kontroller godkjent `prebuilt/` mot kildekoden. Marker uendrede navn og tall som vurderingspunkter, ikke automatisk feil.
2. Prøv norsk fra kaldstart, bytt til et originalspråk og tilbake, og start spillet på nytt. Kontroller lagret valg uten å endre lagringer eller kontoenes Steam-oppsett automatisk.
3. Prøv installasjon, gjentatt installasjon, fjerning og reinstallasjon med andre modder og representative brukerfiler til stede.
4. Vis endrede tekster i riktig sammenheng. Vent til tekstanimatoren er ferdig før skjermbilder tas. Kontroller særlig lange etiketter, dialog, oppdragstekst og innhold med dynamiske parametere.
5. Ved endringer i spesialhåndteringen: prøv Transidors lastetittel, språkbytte i Credits og eventuell videoavspilling med undertekster. Originalspråkene skal fortsatt virke.
6. Kontroller de ferdige distribusjonsarkivene og start det pakkede installatørprogrammet på plattformene som skal støttes.

TextMeshPros `isTextOverflowing` er et diagnostisk signal. Historiske prøver ga også varsler fra skjulte eller tilsynelatende korrekt viste felt. Kombiner målingene med faktisk visning i riktig panel og oppløsning.

Tekst i bilder/teksturer, video- og lydfiler er utenfor oversettelsesomfanget. Slike funn skal ikke legges inn som uferdige krav til den vanlige tekstpakken. En ny spillversjon eller endring i font, I2-tabell eller menylogikk krever ny vurdering av berørte deler.

## Rapportering og dokumentasjon

Oppgi spillbygg, pakkeversjon, plattform, testhandling og observert resultat. Skill mellom strukturkontroll, isolert kjøretidstest, visuell kontroll og faktisk gjennomspilling. Oppdater denne oversikten med nye relevante resultater fremfor å videreføre utdaterte statusavsnitt.

Bevar nødvendige logger lokalt. Publiser korte resultatsammendrag og utvalgte skjermbilder; fjern personlige filstier og ikke legg ut rå originaltekster, spillressurser, lagringer eller hele testprofiler. Om det private testmiljøet er ryddet bort, må det opprettes på nytt før en ny kjøretidsprøve kan hevdes.
