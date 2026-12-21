#!/usr/bin/env python3
"""Flatten ordered NPC dialogue references from kartlegg.py output; no translations."""
import collections,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'local'
contexts=json.loads((root/'contexts.json').read_text())
terms={r['id']:r for r in json.loads((root/'entries.json').read_text())}
rows=[]
for obj in contexts:
    d=obj['data']
    for ci,c in enumerate(d.get('dialogs',[])):
        for ei,e in enumerate(c.get('dialog',[])):
            for li,line in enumerate(e.get('lines',[])):
                key=line.get('line',{}).get('mTerm','')
                rows.append({'file':obj['file'],'object':obj['path_id'],'asset':d.get('m_Name'),
                  'context_index':ci,'context':c.get('dialogContext'),'entry_index':ei,'line_index':li,
                  'speaker':e.get('npcKey'),'starting_speaker':c.get('startingNPCKey'),
                  'id':key,'species':line.get('species'),'trigger':line.get('trigger'),'attitude':line.get('attitude'),
                  'start_trigger':c.get('startTrigger'),'unskippable':c.get('unskippable'),'en':terms.get(key,{}).get('en')})
(root/'dialogue-order.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
unique={r['id'] for r in rows if r['id']}
stats={'dialogue_line_occurrences':len(rows),'distinct_referenced_ids':len(unique),'missing_nonempty_ids':sorted(unique-set(terms)),
 'distinct_speaker_keys':len({r['speaker'] for r in rows if r['speaker']}),'referenced_cut_content':len([k for k in unique if k.startswith('Cut Content/')])}
(root/'context-summary.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2));print(json.dumps(stats,ensure_ascii=False,indent=2))
