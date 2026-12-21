#!/usr/bin/env python3
"""Run only the isolated copy with its Steam-disabling test patcher and private prefix."""
from pathlib import Path
import os,subprocess,argparse,datetime,shutil,json,re
ROOT=Path(__file__).resolve().parents[1]
ap=argparse.ArgumentParser();ap.add_argument('--graphics',action='store_true');ap.add_argument('--name',default=datetime.datetime.now().strftime('%Y%m%d-%H%M%S'));ap.add_argument('--profile',default='prefix');ap.add_argument('--timeout',type=int,default=120);a=ap.parse_args()
if not a.profile.replace('-','').replace('_','').isalnum() or not 1<=a.timeout<=900:raise SystemExit('Invalid test profile or timeout')
game=ROOT/'local/game';prefix=ROOT/'local'/a.profile
if not prefix.is_dir():raise SystemExit('Test prefix does not exist')
if not (game/'BepInEx/patchers/TinykinIsolate.dll').is_file():raise SystemExit('Missing Steam isolation patcher')
wine=Path.home()/'.local/share/Steam/steamapps/common/Proton 11.0/files/bin/wine'
env=os.environ.copy();env.update(WINEPREFIX=str(prefix),WINEDEBUG='-all',WINEDLLOVERRIDES='winhttp=n,b;winemenubuilder.exe=d',XDG_CONFIG_HOME=str(ROOT/'local/home/.config'),XDG_DATA_HOME=str(ROOT/'local/home/.local/share'),XDG_CACHE_HOME=str(ROOT/'local/home/.cache'))
if (game/'scene-test').exists():
    if a.profile!='prefix-scenes':raise SystemExit('Scene test requires its separate profile')
    user_data=prefix/'drive_c/users/steamuser/AppData/LocalLow/tinyBuild Games/Tinykin'
    if not user_data.resolve().is_relative_to(prefix.resolve()):raise SystemExit('Scene profile data escapes private prefix')
    if (prefix/'dosdevices/c:').resolve()!=(prefix/'drive_c').resolve():raise SystemExit('Unexpected C drive mapping')
    env['TINYKIN_SCENE_TEST_PROFILE']='prefix-scenes'
for k in ['SteamAppId','SteamGameId','SteamOverlayGameId','STEAM_COMPAT_DATA_PATH']:env.pop(k,None)
result=ROOT/'local/results'/a.name
result.mkdir(parents=True,exist_ok=False)
logs={'Tinykin_Data/probe-screen.png':'screen.png','Tinykin_Data/dialogue.png':'dialogue.png','Tinykin_Data/glyphs.png':'glyphs.png','unity-test.log':'unity.log','probe.log':'probe.log','BepInEx/LogOutput.log':'bepinex.log'}
for pattern in ['tab-*.png','layout-*.png','views-*.png','scene-*.png']:
    for p in (game/'Tinykin_Data').glob(pattern):p.unlink()
for rel in logs:
    p=game/rel
    if p.exists():p.unlink()
if a.graphics:env['WINEDLLOVERRIDES']+=';d3d11,dxgi=n'
args=[str(wine),'Tinykin.exe','-logFile','unity-test.log']
if not a.graphics:args+=['-batchmode','-nographics']
else:args+=['-force-d3d11','-screen-fullscreen','0','-screen-width','1280','-screen-height','800']
with (result/'wine.log').open('w') as f:
    try:r=subprocess.run(args,cwd=game,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=a.timeout);print('exit',r.returncode)
    except subprocess.TimeoutExpired:print('timeout; see logs');raise
    finally:
        for rel,name in logs.items():
            p=game/rel
            if p.exists():shutil.copyfile(p,result/name)
        for pattern in ['tab-*.png','layout-*.png','views-*.png','scene-*.png']:
            for p in (game/'Tinykin_Data').glob(pattern):shutil.copyfile(p,result/p.name)
        probe=(result/'probe.log').read_text() if (result/'probe.log').exists() else ''
        (result/'result.json').write_text(json.dumps({'probe_completed':'DONE' in probe,'probe_failed':any(word in probe for word in ['FAIL','ERROR','REFUSED','REJECTED']),'graphics':a.graphics,'scene_visits':re.findall(r'SCENES visited (.*)',probe),'scene_incomplete':'SCENES TIMEOUT' in probe},indent=2))
