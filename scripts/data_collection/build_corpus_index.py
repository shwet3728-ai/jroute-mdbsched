#!/usr/bin/env python3
import json, re, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'data/metadata/papers_download_manifest.json').read_text())
patents=json.loads((ROOT/'data/data/metadata/patents_top100_seed.json').read_text())
out=ROOT/'data/data/metadata/corpus_index.json'
rows=[]
for r in manifest['rows']:
    txt=''
    p=Path(r['local_txt'])
    if p.exists(): txt=p.read_text(errors='ignore')
    # compact text sample for matching
    txt_low = re.sub(r'\s+',' ', txt.lower())
    rows.append({
        'corpus_id': f"paper:{r['arxiv_id']}",
        'type':'paper',
        'id': r['arxiv_id'],
        'title': r.get('title_guess',''),
        'source_url': r.get('source_url',''),
        'local_path': r.get('local_txt',''),
        'validation_status': r.get('validation_status',''),
        'score_R': r.get('score_R'),
        'text_chars': len(txt),
        'text': txt_low[:200000], # cap for memory
    })
for p in patents:
    text = ' '.join([p.get('id',''), p.get('title',''), p.get('why_related',''), p.get('status',''), str(p.get('year',''))]).lower()
    rows.append({
        'corpus_id': f"patent:{p['id']}",
        'type':'patent',
        'id': p['id'],
        'title': p.get('title',''),
        'source_url': p.get('source_url',''),
        'local_path': 'data/data/metadata/patents_top100_seed.json',
        'validation_status': 'metadata_only_no_pdf',
        'score_R': None,
        'text_chars': len(text),
        'text': text,
    })
out.write_text(json.dumps({'generated_at':__import__('datetime').datetime.now().isoformat(),'count':len(rows),'rows':rows}, ensure_ascii=False))
print('corpus rows',len(rows),'papers',sum(1 for r in rows if r['type']=='paper'),'patents',sum(1 for r in rows if r['type']=='patent'))
