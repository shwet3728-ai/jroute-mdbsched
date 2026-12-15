#!/usr/bin/env python3
import json, csv, hashlib, re, datetime
from pathlib import Path
from pypdf import PdfReader
ROOT=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
PDF_DIR=ROOT/'papers/pdfs'; EXT_DIR=ROOT/'extracted'/'papers'; META=ROOT/'metadata'
META.mkdir(parents=True, exist_ok=True)
CORE_GROUPS = {
    'llm_inference_serving': [r'\\bllm\\b', r'large language model', r'\\binference\\b', r'\\bserving\\b'],
    'energy_power': [r'energy', r'power', r'joule', r'watt', r'carbon'],
    'routing_selection': [r'rout', r'cascade', r'model selection', r'orchestrat'],
    'kv_cache': [r'kv cache', r'key-value cache', r'prefix cache', r'kv-cache'],
    'memory_locality_data_movement': [r'memory locality', r'data movement', r'bytes? moved', r'memory hierarchy', r'\\bhbm\\b', r'locality'],
    'scheduling_batching_placement': [r'schedul', r'batch', r'placement', r'admission'],
}
SUPPORT_GROUPS = {
    'gpu_datacenter': [r'\\bgpu\\b', r'datacenter', r'data center'],
    'latency_slo': [r'latency', r'ttft', r'\\bslo\\b', r'throughput'],
    'profiling_measurement': [r'profil', r'measure', r'monitor', r'trace'],
    'quantization_efficiency': [r'quantiz', r'efficien'],
    'hardware_memory': [r'accelerator', r'\\bdram\\b', r'\\bsram\\b', r'nvlink', r'\\bcxl\\b'],
}
NEG_GROUPS = {'training_only':[r'\\btraining\\b'],'non_ai_energy':[r'power grid',r'smart grid',r'wind turbine',r'battery health']}

def has_group(text,pats):
    t=text.lower(); return any(re.search(p,t) for p in pats)

def score_text(title, text_sample):
    tl=(title or '').lower(); al=(text_sample or '').lower(); both=tl+'\n'+al
    t_core=sum(1 for p in CORE_GROUPS.values() if has_group(tl,p))
    t_sup=sum(1 for p in SUPPORT_GROUPS.values() if has_group(tl,p))
    a_terms=sum(1 for p in {**CORE_GROUPS,**SUPPORT_GROUPS}.values() if has_group(al,p))
    n_terms=sum(1 for p in NEG_GROUPS.values() if has_group(both,p))
    has_llm=has_group(both,CORE_GROUPS['llm_inference_serving'])
    has_energy=has_group(both,CORE_GROUPS['energy_power'])
    R=3*t_core+2*t_sup+1*a_terms-3*n_terms
    include=(R>=4 and has_llm and has_energy)
    return {'score_R':R,'t_core':t_core,'t_support':t_sup,'a_terms':a_terms,'n_terms':n_terms,'has_llm_inference_serving':has_llm,'has_energy_power':has_energy,'include':include}

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

rows=[]
for pdf in sorted(PDF_DIR.glob('*.pdf')):
    stem=pdf.stem
    m=re.match(r'^(\d+)_(.+)$', stem)
    rank=int(m.group(1)) if m else None
    arxiv_id = m.group(2) if m else stem
    txt_path=EXT_DIR/(stem+'.txt')
    txt = txt_path.read_text(errors='ignore') if txt_path.exists() else ''
    lines=[l.strip() for l in txt.splitlines() if l.strip()]
    # better title heuristic: look for abstract marker
    title=''
    # try first lines before Abstract
    pre=[]
    for l in lines[:60]:
        if l.lower() in ('abstract','1 introduction','introduction'):
            break
        pre.append(l)
    # pick first reasonably long line
    for l in pre[:20]:
        bad = l.lower().startswith('arxiv:') or 'http' in l.lower() or '@' in l or len(l)<12
        if not bad and sum(ch.isalpha() for ch in l) > 10:
            title=l[:260]; break
    if not title: title=arxiv_id
    sample = '\n'.join(lines[:180])[:12000]
    score=score_text(title, sample)
    pages=None
    try: pages=len(PdfReader(str(pdf)).pages)
    except Exception: pages=None
    row={
        'rank':rank,'file':pdf.name,'arxiv_id':arxiv_id,
        'source_url':f'https://arxiv.org/abs/{arxiv_id}',
        'pdf_url':f'https://arxiv.org/pdf/{arxiv_id}.pdf',
        'local_pdf':str(pdf),'local_txt':str(txt_path) if txt_path.exists() else '',
        'sha256':sha256_file(pdf),'bytes':pdf.stat().st_size,'pages':pages,
        'pdf_magic': pdf.read_bytes()[:4]==b'%PDF',
        'text_extracted':txt_path.exists() and len(txt)>200,
        'text_chars':len(txt),
        'title_guess':title,
        **score,
    }
    row['validation_status']='validated_relevant' if (row['include'] and row['pdf_magic'] and row['text_extracted']) else ('downloaded_text_ok_needs_manual_review' if (row['pdf_magic'] and row['text_extracted']) else 'invalid')
    rows.append(row)

rows.sort(key=lambda r:(r['rank'] is None, r['rank'] or 9999))
out={'generated_at':datetime.datetime.now().isoformat(),'count':len(rows),'validated_relevant':sum(1 for r in rows if r['validation_status']=='validated_relevant'),'rows':rows}
(META/'papers_download_manifest.json').write_text(json.dumps(out,indent=2))
with open(META/'papers_download_manifest.csv','w',newline='') as f:
    fields=list(rows[0].keys())
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
print('papers',len(rows),'validated_relevant',out['validated_relevant'],'needs_review',len(rows)-out['validated_relevant'])
# show needs review
for r in rows:
    if r['validation_status']!='validated_relevant':
        print('REVIEW', r['file'][:40], 'R=',r['score_R'], '|', r['title_guess'][:80])
