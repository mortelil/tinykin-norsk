#!/usr/bin/env python3
"""Build Tinykin packages from checked, distributable translation files."""
from pathlib import Path
import argparse, base64, hashlib, importlib.util, json, shutil, sys, zipfile

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent
SHARED = ROOT/'shared' if (ROOT/'shared/core.py').is_file() else PROJECT.parent/'spill-pa-norsk-installer'
VERSION = '0.1.0'
NAMES = ('TinykinNorsk.dll', 'nb.tsv', 'build.txt')

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplisert ID: '+key)
        result[key] = value
    return result

def checked_plugin():
    folder = ROOT/'prebuilt'
    lock = json.loads((ROOT/'prebuilt.lock.json').read_text(encoding='utf-8'))
    if set(lock['files']) != set(NAMES):
        raise ValueError('Uventet innhold i plugin-låsefila')
    for name in NAMES:
        if sha(folder/name) != lock['files'][name]:
            raise ValueError('Endret pluginfil: '+name)
    if sha(PROJECT/'mod/Norsk.cs') != lock['source_sha256']:
        raise ValueError('Kildekoden er endret; kjør --refresh-plugin først')
    texts = {}
    for path in sorted((PROJECT/'nb').glob('*.json')):
        rows = json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)
        if texts.keys() & rows.keys():
            raise ValueError('Duplisert ID mellom språkfiler')
        texts.update(rows)
    decoded = []
    for line in (folder/'nb.tsv').read_text(encoding='utf-8').splitlines():
        key, value = line.split('\t')
        decoded.append((base64.b64decode(key, validate=True).decode('utf-8'),
                        base64.b64decode(value, validate=True).decode('utf-8')))
    if len(texts) != 3455 or unique(decoded) != texts:
        raise ValueError('Pluginens tekster samsvarer ikke med nb/*.json')
    known = json.loads((ROOT/'game-build.json').read_text(encoding='utf-8'))
    meta = (folder/'build.txt').read_text(encoding='utf-8').splitlines()
    expected = [known['files'][name] for name in ('Tinykin_Data/Managed/Game.dll',
                'Tinykin_Data/Managed/I2Localization.dll', 'Tinykin_Data/resources.assets')]
    if meta != expected + [sha(folder/'nb.tsv'), str(len(texts))]:
        raise ValueError('Feil byggmetadata')
    return folder, known

def shared_module():
    if 'shared' not in sys.modules:
        spec = importlib.util.spec_from_file_location('shared', SHARED/'__init__.py',
                                                      submodule_search_locations=[str(SHARED)])
        module = importlib.util.module_from_spec(spec)
        sys.modules['shared'] = module
        spec.loader.exec_module(module)
    return sys.modules['shared']

def refresh_plugin():
    sys.path.insert(0, str(PROJECT/'scripts'))
    from build_mod import build
    folder = build(PROJECT/'local/game', output=ROOT/'prebuilt')
    lock = {'files': {n: sha(folder/n) for n in NAMES},
            'source_sha256': sha(PROJECT/'mod/Norsk.cs')}
    (ROOT/'prebuilt.lock.json').write_text(json.dumps(lock, indent=2)+'\n', encoding='utf-8')
    checked_plugin()

def prepare():
    plugin, known = checked_plugin()
    shared_module()
    from shared.fetch_inputs import fetch
    inputs = ROOT/'inputs'
    inputs.mkdir(exist_ok=True)
    entries = json.loads((ROOT/'inputs.lock.json').read_text(encoding='utf-8'))
    cache = PROJECT.parent/'lil-gator/installer/inputs'
    for item in entries:
        if not (inputs/item['name']).exists() and (cache/item['name']).is_file():
            shutil.copyfile(cache/item['name'], inputs/item['name'])
    entries = fetch(ROOT)
    bundle = ROOT/'bundle'
    if bundle.exists():
        shutil.rmtree(bundle)
    payload = bundle/'payload'
    payload.mkdir(parents=True)
    out = PROJECT/'dist'
    out.mkdir(exist_ok=True)
    manifest = {'schema': 1, 'id': 'tinykin', 'title': 'Tinykin', 'version': VERSION,
      'build': known['steam_build'], 'steam_id': '1599020', 'steam_folder': 'Tinykin',
      'executable': 'Tinykin.exe', 'language_help': 'Velg Norsk bokmål i spillets språkmeny.',
      'launch_title': 'Steam / Proton', 'launch_command': 'WINEDLLOVERRIDES="winhttp=n,b" %command%',
      'launch_help': 'Sett startalternativet for hver Steam-konto. Behold andre startvalg, slå sammen eksisterende WINEDLLOVERRIDES og bruk bare én %command%.',
      'conflicts': ['version.dll', 'dinput8.dll', 'dxgi.dll', 'BepInEx/patchers/TinykinNorsk.dll'],
      'game_checks': known['files'], 'files': {}}
    def add(name, data, kind):
        target = payload/name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        manifest['files'][name] = {'sha256': sha(target), 'kind': kind}
    with zipfile.ZipFile(inputs/'bepinex.zip') as archive:
        for name in archive.namelist():
            if not name.endswith('/') and (name.startswith('BepInEx/core/') or name in ('winhttp.dll', 'doorstop_config.ini', '.doorstop_version')):
                if '..' in Path(name).parts or Path(name).is_absolute():
                    raise ValueError('Ugyldig arkivsti')
                add(name, archive.read(name), 'loader')
    for name in NAMES:
        add('BepInEx/plugins/TinykinNorsk/'+name, (plugin/name).read_bytes(), 'translation')
    (bundle/'game.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    for directory in ('licenses', 'sources'):
        (bundle/directory).mkdir()
    for item in entries:
        if item['name'].endswith('.txt'):
            shutil.copyfile(inputs/item['name'], bundle/'licenses'/item['name'])
        if item['name'].endswith('-source.zip'):
            shutil.copyfile(inputs/item['name'], bundle/'sources'/item['name'])
    shutil.copyfile(SHARED/'LICENSE', bundle/'licenses/Installer-MIT.txt')
    shutil.copyfile(PROJECT/'LICENSE', bundle/'licenses/Translation.txt')
    (bundle/'THIRD-PARTY-NOTICES.txt').write_text(
        'Uoffisiell Tinykin-oversettelse. Ingen originale spillressurser følger med.\n'
        'BepInEx 5.4.23.6 og øvrige biblioteker beholder sine egne lisenser; se licenses/ og sources/.\n'
        +json.dumps(entries, indent=2)+'\n', encoding='utf-8')
    with zipfile.ZipFile(out/f'tinykin-norsk-v{VERSION}-kun-oversettelsen.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in NAMES:
            archive.write(plugin/name, 'BepInEx/plugins/TinykinNorsk/'+name)
        archive.write(ROOT/'BRUK.md', 'LES-MEG.md')
        archive.write(PROJECT/'LICENSE', 'LICENSE')
    print('Kontrollert 3455 bokmålstekster. Pakkepayload klar.')
    return bundle, out

def gui_build():
    shared_module()
    from shared.build_gui import build
    build(ROOT, VERSION, 'tinykin-norsk', 'Tinykin-Norsk', prepare,
          source_paths=('LICENSE', 'README.md', 'SPRAKGUIDE.md', 'BEGREPER.md', 'ARBEIDSVALG.md',
                        'mod/*.cs', 'nb/*.json', 'scripts/*.py', 'tests/*.py', 'tests/*.cs',
                        'installer/prebuilt/*', 'requirements.txt', '.gitattributes',
                        '.github/workflows/*.yml'))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--gui', action='store_true')
    parser.add_argument('--refresh-plugin', action='store_true')
    args = parser.parse_args()
    if args.refresh_plugin:
        refresh_plugin()
    gui_build() if args.gui else prepare()
