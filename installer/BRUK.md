# Installer Tinykin på norsk

Krever Tinykin fra Steam, bygg **10185644**.

## Windows og Linux

1. Pakk ut hele mappa **Tinykin-Norsk** og lukk spillet.
2. Åpne **Spill-pa-norsk.exe** på Windows eller **Spill-pa-norsk** på Linux.
3. Velg mappa med **Tinykin.exe** og trykk **Installer norsk**.
4. Start spillet og velg **Norsk bokmål** i språkmenyen.

BepInEx og oversettelsen følger med. Bruk samme installatør for å fjerne norsk.

## Linux / Proton / SteamOS

Sett dette under spillets startalternativer i Steam:

```
WINEDLLOVERRIDES="winhttp=n,b" %command%
```

Gjør dette for hver Steam-konto. Behold andre startvalg, slå sammen eksisterende WINEDLLOVERRIDES og bruk bare én `%command%`.

## Manuell installasjon

«Kun oversettelsen» krever **BepInEx 5.4.23.6 Windows x64** fra før. Pakk ZIP-en ut ved siden av Tinykin.exe. De tre språkfilene skal ligge i `BepInEx/plugins/TinykinNorsk/`.

Fjern bare denne pluginmappa for å avinstallere manuelt. Etter fjerning brukes engelsk som reserve hvis norsk var valgt. Språkvalget følger spillets brukerprofil og kan deles av Steam-kontoer som bruker samme profil.
