#!/usr/bin/env python3
import json, csv, hashlib, re, datetime
from pathlib import Path
from pypdf import PdfReader
ROOT=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
PDF_DIR=ROOT/'papers/pdfs'; EXT_DIR=ROOT/'extracted'/'papers'; META=ROOT/'metadata'; LOG=ROOT/'notes'/'downloads'
META.mkdir(parents=True, exist_ok=True)

# relevance terms for validation (same groups as collector)
CORE_GROUPS = {
    'llm_inference_serving': [r'\\bllm\\b', r'large language model', r'inference', r'serving'],
    'energy_power': [r'energy', r'power', r'joule', r'watt', r'carbon'],
    'routing_selection': [r'rout', r'cascade', r'model selection', r'orchestrat'],
    'kv_cache': [r'kv cache', r'key-value cache', r'prefix cache'],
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
    arxiv_id=m.group(2).replace('_','/') if m else stem
    # normalize common arxiv id
    arxiv_id = m.group(2) if m else stem
    txt_path=EXT_DIR/(stem+'.txt')
    txt=''
    if txt_path.exists(): txt=txt_path.read_text(errors='ignore')
    # title heuristic: first non-empty lines
    lines=[l.strip() for l in txt.splitlines() if l.strip()]
    title=''
    for l in lines[:30]:
        if len(l)>15 and not l.lower().startswith('arxiv:') and 'http' not in l.lower():
            title=l[:220]; break
    if not title: title=arxiv_id
    sample = '\n'.join(lines[:120])[:6000]
    score=score_text(title, sample)
    # pdf meta
    pages=None
    try:
        pages=len(PdfReader(str(pdf)).pages)
    except Exception:
        pages=None
    row={
        'rank':rank,'file':pdf.name,'arxiv_id':arxiv_id,
        'source_url':f'https://arxiv.org/abs/{arxiv_id}',
        'pdf_url':f'https://arxiv.org/pdf/{arxiv_id}.pdf',
        'local_pdf':str(pdf),'local_txt':str(txt_path) if txt_path.exists() else '',
        'sha256':sha256_file(pdf),'bytes':pdf.stat().st_size,'pages':pages,
        'pdf_magic': pdf.read_bytes()[:4]==b'%PDF',
        'text_extracted':txt_path.exists(),'text_chars':len(txt),
        'title_guess':title,
        **score,
        'validation_status':'validated_relevant' if (score['include'] and pdf.read_bytes()[:4]==b'%PDF' and txt_path.exists()) else ('downloaded_needs_review' if pdf.read_bytes()[:4]==b'%PDF' else 'invalid_pdf')
    }
    rows.append(row)

out={'generated_at':datetime.datetime.now().isoformat(),'count':len(rows),'rows':rows}
(META/'papers_download_manifest.json').write_text(json.dumps(out,indent=2))
with open(META/'papers_download_manifest.csv','w',newline='') as f:
    fields=list(rows[0].keys()) if rows else []
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
# summary
rel=sum(1 for r in rows if r['validation_status']=='validated_relevant')
print('papers',len(rows),'validated_relevant',rel,'needs_review',len(rows)-rel)
