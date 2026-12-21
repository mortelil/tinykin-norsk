#!/usr/bin/env python3
"""Compile against private Steam references; original DLLs never go in output."""
from pathlib import Path
import argparse,subprocess,hashlib,base64,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(game, test=False, probe=False, output=None):
    if not test:
        from validate import validate
        report=validate(True)
        if report['errors']:raise SystemExit('Ugyldig oversettelse: '+str(report['errors']))
    known=json.loads((ROOT/'installer/game-build.json').read_text())
    for rel,want in known['files'].items():
        if digest(game/rel)!=want:raise SystemExit('Ukjent spillbygg: '+rel)
    managed=game/'Tinykin_Data/Managed';core=game/'BepInEx/core'
    dest=output or game/'BepInEx/plugins/TinykinNorsk';dest.mkdir(parents=True,exist_ok=True)
    sdks=subprocess.check_output(['dotnet','--list-sdks'],text=True).splitlines()
    matches=[(line.split()[0],line.split('[',1)[1].rstrip(']')) for line in sdks if line.startswith('8.')]
    if not matches:raise SystemExit('.NET SDK 8 mangler')
    version,sdk_root=matches[-1];csc=Path(sdk_root)/version/'Roslyn/bincore/csc.dll'
    refs=[managed/(n+'.dll') for n in ['mscorlib','System','System.Core','netstandard','UnityEngine','UnityEngine.CoreModule','UnityEngine.ImageConversionModule','Unity.TextMeshPro','UnityEngine.UI','UnityEngine.UIModule','Game','I2Localization']]
    refs.extend(core/x for x in ['BepInEx.dll','0Harmony.dll'])
    def compile(src,out,extra=(),sources=()):
        subprocess.run(['dotnet',str(csc),'-nologo','-deterministic+','-nostdlib','-noconfig','-target:library',*['-r:'+str(r) for r in refs+list(extra)],'-out:'+str(out),str(src),*[str(x) for x in sources]],check=True)
    compile(ROOT/'mod/Norsk.cs',dest/'TinykinNorsk.dll')
    if test or probe:
        patchers=game/'BepInEx/patchers';patchers.mkdir(exist_ok=True)
        compile(ROOT/'tests/Isolate.cs',patchers/'TinykinIsolate.dll',[core/'Mono.Cecil.dll'])
        compile(ROOT/'tests/Probe.cs',game/'BepInEx/plugins/Probe.dll',[managed/'Unity.InputSystem.dll',managed/'Unity.TextMeshPro.dll',managed/'UnityEngine.UI.dll',managed/'UnityEngine.ScreenCaptureModule.dll',managed/'UnityEngine.AnimationModule.dll',managed/'UnityEngine.UIModule.dll'],[ROOT/'tests/Views.cs',ROOT/'tests/Scenes.cs'])
        terms=json.loads((ROOT/'local/i2-source.json').read_text())['mSource']['mTerms']
        hashes=[]
        for i in range(8):
            original=''.join(base64.b64encode(t['Term'].encode()).decode()+'\t'+base64.b64encode(t['Languages'][i].encode()).decode()+'\n' for t in terms)
            hashes.append(hashlib.sha256(original.encode()).hexdigest())
        (game/'original-languages.txt').write_text('\n'.join(hashes)+'\n')
        if not (game/'plan.txt').exists():(game/'plan.txt').write_text('English,Norwegian Bokmal,French,Norwegian Bokmal')
    texts={'Ridmi/Info/Jump':'TEST ÆØÅ æøå <input="Jump">'} if test else json.loads((ROOT/'local/validated.json').read_text())
    payload='\n'.join(base64.b64encode(k.encode()).decode()+'\t'+base64.b64encode(v.encode()).decode() for k,v in texts.items())+'\n'
    (dest/'nb.tsv').write_text(payload,encoding='utf8')
    (dest/'build.txt').write_text('\n'.join([digest(managed/'Game.dll'),digest(managed/'I2Localization.dll'),digest(game/'Tinykin_Data/resources.assets'),digest(dest/'nb.tsv'),str(len(texts))])+'\n')
    return dest
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('game',type=Path);ap.add_argument('--test',action='store_true');ap.add_argument('--probe',action='store_true');a=ap.parse_args()
    game=a.game.resolve()
    if not game.is_relative_to((ROOT/'local').resolve()):raise SystemExit('Build only into a private copy under tinykin/local')
    print(build(game,a.test,a.probe))
