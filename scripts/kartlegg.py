#!/usr/bin/env python3
"""Read Steam files through private copies. No game writes and no translation."""
import argparse, collections, hashlib, json, re, shutil
from functools import lru_cache
from pathlib import Path
import UnityPy
from UnityPy.helpers.TypeTreeGenerator import TypeTreeGenerator
from UnityPy.helpers.TypeTreeNode import TypeTreeNode
ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / 'local'
def dump(name, value):
    (LOCAL / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()
@lru_cache(maxsize=256)
def fixed_nodes(generator, assembly, name):
    nodes = json.loads(generator.get_nodes_as_json(assembly, name))
    # TypeTreeGeneratorAPI 0.0.10 needs these corrections for this I2 build.
    for n in nodes:
        if n['m_Name'] == 'm_Enabled': n['m_MetaFlag'] |= 16384
        if n['m_Name'] in ('Languages', 'Languages_Touch'): n['m_Type'] = 'vector'
    return TypeTreeNode.from_list(nodes)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--game',type=Path,default=Path.home()/'.local/share/Steam/steamapps/common/Tinykin')
    ap.add_argument('--all-bundles',action='store_true',help='Copy and inventory all bundles (~4.6 GB total private data).')
    a=ap.parse_args(); data=a.game/'Tinykin_Data'
    if LOCAL.resolve().is_relative_to(a.game.resolve()): raise SystemExit('Output must be outside game')
    LOCAL.mkdir(exist_ok=True)
    files=[data/'resources.assets',data/'globalgamemanagers.assets',data/'globalgamemanagers',*sorted((data/'Managed').glob('*.dll'))]
    bundles=sorted((data/'StreamingAssets/aa/StandaloneWindows64').glob('*.bundle'))
    if not a.all_bundles: bundles=[p for p in bundles if p.name=='gamedata_assets_all.bundle' or 'scriptables' in p.name]
    files+=bundles
    hashes={}
    for p in files:
        rel=p.relative_to(data); dest=LOCAL/'input'/rel;dest.parent.mkdir(parents=True,exist_ok=True)
        h=sha(p);hashes[str(rel)]=h
        if not dest.exists() or sha(dest)!=h: shutil.copyfile(p,dest)
        assert sha(dest)==h
    dump('input-hashes.json',hashes)
    inp=LOCAL/'input'; env=UnityPy.load(str(inp/'resources.assets'))
    version=next(iter(env.files.values())).unity_version
    gen=TypeTreeGenerator(version);gen.load_local_dll_folder(str(inp/'Managed'))
    obj=next(o for o in env.objects if o.type.name=='MonoBehaviour' and o.read_typetree(check_read=False).get('m_Name')=='I2Languages')
    script=obj.parse_monobehaviour_head().m_Script.read()
    node=fixed_nodes(gen,script.m_AssemblyName,script.m_Namespace+'.'+script.m_ClassName)
    tree=obj.read_typetree(node); raw=obj.get_raw_data();obj.save_typetree(tree,node)
    assert obj.get_raw_data()==raw, 'I2 object round trip changed bytes'
    rebuilt=env.file.save(); (LOCAL/'resources-roundtrip.assets').write_bytes(rebuilt)
    check=UnityPy.load(rebuilt)
    again=next(o for o in check.objects if o.path_id==obj.path_id)
    assert again.read_typetree(node)==tree
    original={o.path_id:o.get_raw_data() for o in env.objects}
    assert original=={o.path_id:o.get_raw_data() for o in check.objects}
    dump('i2-source.json',tree)
    source=tree['mSource'];terms=source['mTerms'];langs=source['mLanguages'];en=next(i for i,l in enumerate(langs) if l['Code']=='en')
    keys=[t['Term'] for t in terms];assert len(keys)==len(set(keys))
    rows=[];tokens=collections.Counter();dups=collections.defaultdict(list)
    for index,t in enumerate(terms):
        text=t['Languages'][en];marks=re.findall(r'<[^>]+>|\{[^{}]+\}|\[i2[^\]]+\]',text)
        tokens.update(marks)
        if text.strip():dups[text].append(t['Term'])
        rows.append({'index':index,'id':t['Term'],'type':t['TermType'],'en':text,'tokens':marks,'newlines':re.findall(r'\r\n|\r|\n',text),'characters':len(text)})
    dump('entries.json',rows);dump('duplicate-texts.json',{k:v for k,v in dups.items() if len(v)>1});dump('tokens.json',dict(tokens))
    summary={'unity':version,'source_path_id':obj.path_id,'languages':langs,'terms':len(terms),'unique_ids':len(set(keys)),
      'nonempty_english':sum(bool(r['en'].strip()) for r in rows),'unique_nonempty_english':len(dups),
      'english_words_approx':sum(len(re.findall(r"\b[\w’'-]+\b",re.sub(r'<[^>]+>|\{[^{}]+\}','',r['en']))) for r in rows if r['type']==0),
      'groups':dict(collections.Counter(k.split('/')[0] for k in keys)),
      'term_types':dict(collections.Counter(r['type'] for r in rows)),
      'object_roundtrip_bytes_identical':True,'all_objects_preserved':True,
      'asset_file_bytes_identical':rebuilt==(inp/'resources.assets').read_bytes(),
      'all_bundles_scanned':a.all_bundles}
    contexts=[];fonts=[];ui=[];images=[];errors=[];sources=[]
    for p in [inp/'resources.assets',*[inp/x.relative_to(data) for x in bundles]]:
        e=UnityPy.load(str(p))
        for o in e.objects:
            if o.type.name in ('Texture2D','Sprite'):
                try: images.append({'file':p.name,'path_id':o.path_id,'type':o.type.name,'name':o.read().m_Name})
                except Exception as ex: errors.append([p.name,o.path_id,str(ex)])
            if o.type.name!='MonoBehaviour':continue
            try:
                if p.name=='resources.assets':
                    head=o.parse_monobehaviour_head();sc=head.m_Script.read()
                    nd=fixed_nodes(gen,sc.m_AssemblyName,(sc.m_Namespace+'.' if sc.m_Namespace else '')+sc.m_ClassName)
                    t=o.read_typetree(nd)
                else:t=o.read_typetree()
                if 'mSource' in t or 'mTerms' in t:sources.append([p.name,o.path_id,t.get('m_Name')])
                if any(k in t for k in ('dialogs','dialogData','dialog','startingNPCKey','NPCsCollection','NPCCollection')):
                    contexts.append({'file':p.name,'path_id':o.path_id,'data':t})
                if 'm_CharacterTable' in t:
                    chars={c['m_Unicode'] for c in t['m_CharacterTable']}
                    fonts.append({'file':p.name,'path_id':o.path_id,'name':t.get('m_Name'),'characters':len(chars),
                      'norwegian':{c:ord(c) in chars for c in 'æøåÆØÅ'},'fallbacks':t.get('m_FallbackFontAssetTable'),
                      'population_mode':t.get('m_AtlasPopulationMode')})
                if 'm_text' in t:
                    ui.append({'file':p.name,'path_id':o.path_id,**{k:t.get(k) for k in ('m_text','m_fontAsset','m_fontSize','m_enableAutoSizing','m_fontSizeMin','m_fontSizeMax','m_overflowMode','m_enableWordWrapping','m_margin')}})
            except Exception as ex:errors.append([p.name,o.path_id,str(ex)[:200]])
    dump('contexts.json',contexts);dump('fonts.json',fonts);dump('ui.json',ui);dump('image-inventory.json',images);dump('scan-errors.json',errors)
    summary.update(context_objects=len(contexts),font_assets=len(fonts),ui_text_objects=len(ui),image_objects=len(images),scan_errors=len(errors),localization_sources=sources)
    for p in files:assert sha(p)==hashes[str(p.relative_to(data))], 'Steam source changed during read'
    dump('summary.json',summary);print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
