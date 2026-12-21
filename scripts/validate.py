#!/usr/bin/env python3
"""Validate ID coverage and control syntax against the user's local Steam extract."""
from pathlib import Path
import argparse,collections,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
TOKENS=re.compile(r'<[^>]+>|\{[^{}]+\}|\[i2[^\]]+\]|\\[nrt]')
NL=re.compile(r'\r\n|\r|\n')
def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out:raise ValueError('Duplisert nøkkel: '+k)
        out[k]=v
    return out

def validate(complete=False):
    src={r['id']:r for r in json.loads((ROOT/'local/entries.json').read_text()) if r['type']==0 and r['en'].strip()}
    nb={};errors=[];long=[];unchanged=[]
    for p in sorted((ROOT/'nb').glob('*.json')):
        try:part=json.loads(p.read_text(encoding='utf8'),object_pairs_hook=unique)
        except (ValueError,OSError) as ex:errors.append(str(p)+': '+str(ex));continue
        for k,v in part.items():
            if k in nb:errors.append(k+': overlappende filer')
            nb[k]=v
            if k not in src:errors.append(k+': ukjent/ikke oversettbar ID');continue
            en=src[k]['en']
            if not isinstance(v,str) or not v.strip() or '\0' in v:errors.append(k+': tom/ugyldig verdi');continue
            if TOKENS.findall(en)!=TOKENS.findall(v):errors.append(k+': endrede koder')
            if NL.findall(en)!=NL.findall(v):errors.append(k+': endrede linjeskift')
            if v==en:unchanged.append(k)
            a=len(TOKENS.sub('',en));b=len(TOKENS.sub('',v))
            if b>max(a*1.35,a+25):long.append({'id':k,'source_chars':a,'nb_chars':b})
    missing=sorted(set(src)-set(nb))
    if complete and missing:errors.append('Mangler '+str(len(missing))+' ID-er')
    result={'required':len(src),'present':len(nb),'missing_count':len(missing),'missing':missing,'errors':errors,'unchanged':unchanged,'length_warnings':long}
    (ROOT/'local/validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    if complete and not errors:(ROOT/'local/validated.json').write_text(json.dumps(nb,ensure_ascii=False,indent=2))
    return result
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--complete',action='store_true');a=ap.parse_args();r=validate(a.complete)
    print(json.dumps({k:r[k] for k in ['required','present','missing_count','errors']},ensure_ascii=False,indent=2))
    sys.exit(bool(r['errors']))
