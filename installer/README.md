# Bygg installatøren

```
git clone --recurse-submodules https://github.com/mortelil/tinykin-norsk.git
cd tinykin-norsk
python -m pip install -r installer/requirements.txt
python installer/package.py --gui
```

Windows-bygg gjøres på Windows og Linux-bygg på Linux. GitHub Actions bygger begge. Installatøren bruker den fastlåste felleskoden i `installer/shared`.

`installer/prebuilt/` inneholder bare vårt språktillegg og bokmålstekstene. Pakkebyggingen sammenligner dem med `nb/*.json`, kildekoden og kontrollsummene før bruk. Ingen spillressurser behøves på byggserveren.

For å kompilere selve tillegget på nytt: legg egne spillfiler fra riktig bygg og BepInEx-biblioteker i `local/game`, gjør uttrekk med `scripts/kartlegg.py`, installer .NET SDK 8 og kjør `python installer/package.py --refresh-plugin`. Dette oppdaterer `prebuilt/` og låsefila. Kilde- og språkfiler må holdes synkronisert med den kompilerte utgaven.

`python installer/package.py` bygger payload og manuell ZIP. `--gui` bygger også den grafiske installatøren. Ferdige filer ligger i `dist/`.

Se også [teknisk vedlikehold](../VEDLIKEHOLD.md) for tekstformat, språkvalg og oppdatering av tillegget, og [testgrunnlaget](../TESTING.md) for relevante regresjonsprøver.
