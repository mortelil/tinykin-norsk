# Teknisk vedlikehold av Tinykin på norsk

Denne veiledningen beskriver den publiserte løsningen i **0.1.0**, samordnet fra undersøkelsesnotater, testresultater og repoets kode. Den erstatter tidlige forslag om hvordan oversettelsen kunne lastes inn. Se [testgrunnlaget](TESTING.md), [språkguiden](SPRAKGUIDE.md), [begrepene](BEGREPER.md) og [arbeidsvalgene](ARBEIDSVALG.md).

## Støttet spill og arkitektur

Spillgrunnlaget er Steam-app **1599020**, bygg **10185644**, med vist spillversjon **1.2.1848**. Undersøkelsen identifiserte Unity **2020.3.35f1**, Mono Windows x64 og I2 Localization **2.8.13f1**. Kontrollerte ressursversjoner står i [installer/game-build.json](installer/game-build.json).

Tillegget bruker **BepInEx 5.4.23.6 Windows x64**. På Linux og SteamOS brukes Windows-spillet gjennom Proton; adapteren har ingen native Linux-variant. Startalternativer og forholdet mellom Steam-kontoer og brukerprofiler er beskrevet i [installasjonsveiledningen](installer/BRUK.md).

Ansvarsdelingen er:

- `mod/Norsk.cs` registrerer bokmål i I2 og håndterer språkvalg, flagg, språkbytte og de to avgrensede visningsrettingene nedenfor.
- `nb/a.json`, `nb/b.json` og `nb/c.json` inneholder de norske tekstene med originale term-ID-er. Filinndelingen er en arbeidsdeling, ikke spillets dialogrekkefølge.
- `scripts/build_mod.py` validerer tekstene og bygger `TinykinNorsk.dll`, `nb.tsv` og `build.txt` fra lokale referanser.
- `installer/package.py` kontrollerer og pakker det forhåndsbygde tillegget sammen med låste avhengigheter. Den felles installasjonsmotoren ligger i submodulen `installer/shared`.

Utgave 0.1.0 låser fellesinstallatøren til commit `b70ecc7d857c9b44d00b025d4a3fa4b84bdad753`. Nyere fellesreleaser tas ikke i bruk automatisk. Ved en senere oppdatering må submodul, adapter, lisensvedlegg og tester vurderes samlet.

## Tekstformat og omfang

Originaltabellen er `I2Languages`, et `I2.Loc.LanguageSourceAsset` i `Tinykin_Data/resources.assets`. Det undersøkte objektet hadde path-ID 1565. Dette er et funn for det støttede bygget, ikke en universell objektadresse.

Tabellen inneholder **3650 unike term-ID-er**: 3637 teksttermer og 13 sprite-/ressursreferanser. **3455 ikke-tomme engelske teksttermer** har norske verdier, inkludert utfordringsinnhold og tekst merket som utklippet innhold. Tomme kildefelt fylles ikke med oppdiktet tekst, og ressursreferanser behandles ikke som vanlig prosa.

ID-ene er bokstavelige nøkler og kan inneholde mellomrom, aksenter og uvanlige endelser. Ikke trim, normaliser eller slå sammen dem, heller ikke når flere ID-er har lik tekst. Ved kontekstkartlegging bevares indeksene i `dialogs → dialog → lines`; alfabetisk sortering beskriver ikke dialogrekkefølgen. Dynamisk og betinget tekst krever egen kontekstkontroll.

Bevar blant annet `<input="Jump">`, `<sprite name="Pollen">`, `{[RequiredPollen]}`, `{[time]}`, `{[record]}`, effektkoder, plattformmarkører og linjeskift. Enkelte effektkoder har tilsiktet ingen sluttkode. [scripts/validate.py](scripts/validate.py) sammenligner markørene med et lokalt originaluttrekk.

`nb.tsv` har én rad per tekstfelt: base64-kodet UTF-8-ID, tabulator og base64-kodet UTF-8-verdi. Kodingen gjør at linjeskift og tabulatorer i innholdet ikke bryter radformatet. `build.txt` inneholder fem linjer: SHA-256 for `Game.dll`, `I2Localization.dll`, `resources.assets` og `nb.tsv`, deretter antall tekstfelt. Disse filene skal genereres samlet.

## Innlasting og lagret språkvalg

`Norsk.Awake()` kontrollerer spillressursene og tekstpakken før hookene aktiveres. Ved feil avbrytes aktiveringen og feilen logges. `AddSource()` gjenkjenner sentraltabellen, kontrollerer forventet språk-/termantall og nøkkelkonflikter, og legger til **Norwegian Bokmal / nb** som niende språk. De åtte eksisterende språkposisjonene beholdes. Norske verdier settes der de finnes; øvrige felt får engelsk reserveverdi.

Språklabelen er `UI/Settings/Norwegian Bokmal`, med visningsteksten «Norsk bokmål». Det norske flagget genereres av tillegget. Det leveres ingen nye fontfiler; de undersøkte spillskriftene har æøåÆØÅ.

Bokmål markeres med PlayerPrefs-nøkkelen `mortelil.tinykin.nb`. Spillets ordinære språkpreferanser beholder engelsk som kompatibel reserveverdi. Hookene rundt oppstart og språkbytte gjenoppretter norsk når flagget er valgt. Dette er nødvendig fordi spillets Bootstrap ellers kan overstyre I2-valget.

Flagget tilhører spillets brukerprofil, ikke en egen Steam-konto-ID. Flere Steam-kontoer som bruker samme profil kan derfor dele språkvalget. Ved fjerning av tillegget kan spillet falle tilbake til engelsk; ved reinstallasjon kan flagget gjenopprette norsk. Test begge tilfeller når språkvalget endres.

## Avgrensede rettinger utenfor språktabellen

**Kreditering:** `ApplyCreditTail()` håndterer én statisk tekstblokk i Credits-scenen, på `Partner_SockMonkey/CreditName`. Bindeordet foran Minnie the Pug byttes til norsk når bokmål er aktivt. Navn og linjeskift bevares, og originalteksten gjenopprettes ved språkbytte. Dette feltet inngår ikke i tallet 3455.

**Lastetittel:** `LoadingTitle()` retter den høyt plasserte U+002D-bindestreken i norske lastetitler med fonten `CCDigitalDeliveryDisplay SDF`. Rettelsen bruker `<voffset=-0.169em>` rundt bindestreken i visningsteksten. Den endrer ikke term-ID, originalfont eller andre språk. Behold avgrensningen til riktig felt, font og språk, og kontroller blant annet Transidor visuelt ved endringer.

**Videoundertekster:** Det undersøkte byggets `IntroVideoSubtitles` har 11 tidsstyrte referanser, `Intro_Cinematic/Sentence1`–`Sentence11`, som finnes i `nb/c.json`. Spillet henter tekstene gjennom I2. Video- og lydfilene endres ikke. De øvrige åtte undersøkte VideoData-postene hadde ingen undertekstreferanse; dette er ikke et løfte om samme struktur i framtidige spillbygg.

**Bilder og teksturer:** Grafisk tekst er utenfor oversettelsesomfanget. Fragile er blant annet barens egennavn og beholdes på skiltet. Enkelte magasinomslag har fransk eller engelsk grafisk tekst. Eksperimenter med oversatte omslagsetiketter inngår ikke i produksjonskoden og skal ikke gjeninnføres som en generell retting av tekstdekningen.

## Kontroller uten spillkopi

Disse kommandoene bruker Python-standardbiblioteket og repoets publiserte filer. De laster ikke ned spill eller byggeavhengigheter:

```sh
python3 -m unittest discover -s tests -p test_prebuilt.py -v
python3 -m unittest discover -s tests -p test_validation.py -v
```

`test_prebuilt.py` kontrollerer sammenhengen mellom kildekode, låsefil, byggmetadata, DLL og alle 3455 norske tekster. Testen viser også at endret kode, tekst eller binærfil avvises. `test_validation.py` bruker oppdiktede tekster til å kontrollere at feil ID-er, manglende tekst, duplikater og endrede markører/linjeskift oppdages. Dette er ikke en ny sammenligning mot spillets originaltabell.

## Når tekst eller plugin skal endres

Bruk Python 3.12 for prosjektets analyse- og byggeoppsett. Opprett et eget virtuelt miljø, installer [requirements.txt](requirements.txt), og bruk en isolert kopi av riktig spillbygg under `local/game`. Pluginbygg krever også .NET SDK 8 og de låste BepInEx-referansene i kopien. Ikke bruk den vanlige Steam-installasjonen som byggemål.

```sh
python scripts/kartlegg.py --game local/game
python scripts/kontekst.py
python scripts/validate.py --complete
```

Kartleggingen kopierer nødvendige ressurser til `local/input` og lager blant annet `entries.json`, `i2-source.json` og kontekstdata. Uttrekket inkluderer en uendret les/skriv/gjenles-prøve. `fixed_nodes()` inneholder versjonsspesifikke typetrerettelser for `m_Enabled`, `Languages` og `Languages_Touch`; revurder dem ved nye spill- eller verktøyversjoner. Ikke hopp over en feilet rundtursprøve.

`--all-bundles` kan brukes ved bredere kontekst-/UI-kartlegging, men kopierer flere gigabyte. Det trengs ikke for vanlig bygging fra `installer/prebuilt/`. Ikke opprett en full spillkopi eller et stort uttrekk bare for å redigere dokumentasjon.

Etter validering brukes `python installer/package.py --refresh-plugin` til å bygge til `installer/prebuilt/`, oppdatere `prebuilt.lock.json` og klargjøre pakken. Dette krever også installatørens byggeavhengigheter og submodul; se [byggeveiledningen](installer/README.md). Ikke oppdater låsefilens kontrollsummer manuelt for å skjule avvik. Endret spillbygg krever ny undersøkelse, ikke bare nye hasher.

## Pakking, testing og publisering

Følg [installer/README.md](installer/README.md) for Windows-/Linux-bygg. Pakkebyggingen fra godkjente `prebuilt/`-filer krever ingen originale spillressurser. Etter at `installer/package.py` har laget bundle, kan `test_installer.py` kjøres med fellesinstallatørens avhengigheter; den bruker syntetiske spillmapper.

Når GUI-arkivene er bygd, kan `python scripts/audit_package.py` kontrollere lokale pakker, innhold og kontrollsummer. Filnavnkontrollen erstatter ikke en gjennomgang av hva som faktisk pakkes. GitHub-workflowen bygger Windows og Linux, kjører testene og starter det ferdige grensesnittet med `--smoke-test`.

Kjør relevante språk- og installasjonsprøver i en separat spillkopi ved kode- eller tekstendringer; se [TESTING.md](TESTING.md). `scripts/run_probe.py` er et lokalt testverktøy med forventninger om blant annet Proton 11.0 og egne testtillegg, ikke en generell installasjonsoppskrift for spillere. Spill og installatør må være avsluttet før filutskifting; tillegget er ikke laget for hot-unload.

Publiser egne tekstfiler, kode, tillatte avhengigheter og påkrevde lisens-/kildevedlegg. Originale spillressurser, engelske uttrekk, dekompilert spillkode, lagringer, private profiler og testtillegg skal ikke følge utgivelsen. Kontroller særlig at `Probe.dll` og `TinykinIsolate.dll` ikke kommer med. Hold private forsøkslogger og eldre statusnotater utenfor den gjeldende vedlikeholdsveiledningen.
