#!/usr/bin/env python3
"""Collect related arXiv papers with explicit relevance scoring and validation.

Outputs:
- data/metadata/papers_arxiv_candidates.jsonl
- data/data/metadata/papers_top100.csv
- metadata/papers_top100.json
- data/literature/pdfs/*.pdf (downloaded when available)
- data/literature/extracted_text/*.txt
- notes/downloads/paper_download_log.jsonl
"""
from __future__ import annotations
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
import json, csv, re, time, os, hashlib, sys, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
META = ROOT/'metadata'
PDF_DIR = ROOT/'papers'/'pdfs'
EXT_DIR = ROOT/'extracted'/'papers'
LOG = ROOT/'notes'/'downloads'
for p in [META, PDF_DIR, EXT_DIR, LOG]:
    p.mkdir(parents=True, exist_ok=True)

QUERIES = [
    'all:"LLM inference energy" AND all:"serving"',
    'all:"energy efficient LLM serving"',
    'all:"LLM routing energy joules"',
    'all:"model routing energy inference"',
    'all:"LLM scheduling KV cache energy"',
    'all:"KV cache memory locality LLM serving"',
    'all:"data movement energy LLM inference"',
    'all:"power aware LLM serving"',
    'all:"carbon aware LLM inference"',
    'all:"GPU inference energy measurement LLM"',
    'all:"quality aware routing LLM cost energy"',
    'all:"prefix caching LLM serving energy"',
]

CORE_GROUPS = {
    'llm_inference_serving': [r'\\bllm\\b', r'large language model', r'inference', r'serving'],
    'energy_power': [r'energy', r'power', r'joule', r'watt', r'carbon'],
    'routing_selection': [r'rout', r'cascade', r'model selection', r'orchestrat'],
    'kv_cache': [r'kv cache', r'key-value cache', r'prefix cache'],
    'memory_locality_data_movement': [r'memory locality', r'data movement', r'bytes? moved', r'memory hierarchy', r'hbm', r'locality'],
    'scheduling_batching_placement': [r'schedul', r'batch', r'placement', r'admission'],
}
SUPPORT_GROUPS = {
    'gpu_datacenter': [r'gpu', r'datacenter', r'data center'],
    'latency_slo': [r'latency', r'ttft', r'slo', r'throughput'],
    'profiling_measurement': [r'profil', r'measure', r'monitor', r'trace'],
    'quantization_efficiency': [r'quantiz', r'efficien'],
    'hardware_memory': [r'accelerator', r'dram', r'sram', r'nvlink', r'cxl'],
}
NEG_GROUPS = {
    'training_only': [r'\\btraining\\b'],
    'non_ai_energy': [r'power grid', r'smart grid', r'wind turbine', r'battery health'],
}


def norm(s): return re.sub(r'\\s+', ' ', (s or '')).strip()

def has_group(text, pats):
    t = text.lower()
    return any(re.search(p, t) for p in pats)

def score_record(title, abstract):
    title_l = (title or '').lower()
    abs_l = (abstract or '').lower()
    both = title_l + '\n' + abs_l
    t_core = sum(1 for pats in CORE_GROUPS.values() if has_group(title_l, pats))
    t_sup = sum(1 for pats in SUPPORT_GROUPS.values() if has_group(title_l, pats))
    a_terms = sum(1 for pats in {**CORE_GROUPS, **SUPPORT_GROUPS}.values() if has_group(abs_l, pats))
    n_terms = sum(1 for pats in NEG_GROUPS.values() if has_group(both, pats))
    # required gates
    has_llm = has_group(both, CORE_GROUPS['llm_inference_serving'])
    has_energy = has_group(both, CORE_GROUPS['energy_power'])
    R = 3*t_core + 2*t_sup + 1*a_terms - 3*n_terms
    include = (R >= 4 and has_llm and has_energy)
    return {
        'score_R': R,
        't_core': t_core,
        't_support': t_sup,
        'a_terms': a_terms,
        'n_terms': n_terms,
        'has_llm_inference_serving': has_llm,
        'has_energy_power': has_energy,
        'include': include,
    }


def fetch_arxiv(query, start=0, max_results=50):
    base = 'http://export.arxiv.org/api/query?'
    params = {
        'search_query': query,
        'start': start,
        'max_results': max_results,
        'sortBy': 'relevance',
        'sortOrder': 'descending',
    }
    url = base + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={'User-Agent': 'energy-efficient-ai-research/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        xml = r.read()
    ns = {'a':'http://www.w3.org/2005/Atom'}
    root = ET.fromstring(xml)
    out = []
    for e in root.findall('a:entry', ns):
        title = norm(e.findtext('a:title', default='', namespaces=ns))
        abstract = norm(e.findtext('a:summary', default='', namespaces=ns))
        id_url = norm(e.findtext('a:id', default='', namespaces=ns))
        published = norm(e.findtext('a:published', default='', namespaces=ns))
        updated = norm(e.findtext('a:updated', default='', namespaces=ns))
        authors = [norm(a.findtext('a:name', default='', namespaces=ns)) for a in e.findall('a:author', ns)]
        cats = [c.attrib.get('term','') for c in e.findall('a:category', ns)]
        pdf_url = None
        for link in e.findall('a:link', ns):
            if link.attrib.get('title') == 'pdf':
                pdf_url = link.attrib.get('href')
            elif link.attrib.get('type') == 'application/pdf':
                pdf_url = link.attrib.get('href')
        arxiv_id = id_url.rsplit('/',1)[-1]
        out.append({
            'source':'arxiv', 'id':arxiv_id, 'id_url':id_url, 'title':title, 'abstract':abstract,
            'published':published, 'updated':updated, 'authors':authors, 'categories':cats,
            'pdf_url':pdf_url, 'query':query,
        })
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def extract_pdf_text(pdf_path, txt_path):
    # try pdftotext first
    import subprocess
    try:
        r = subprocess.run(['pdftotext', '-layout', str(pdf_path), str(txt_path)], capture_output=True, text=True)
        if r.returncode == 0 and txt_path.exists():
            txt = txt_path.read_text(errors='ignore')
            return {'ok': True, 'method':'pdftotext', 'chars': len(txt)}
    except Exception as e:
        pass
    # fallback pypdf
    try:
        from pypdf import PdfReader
        reader = PdfReader(str(pdf_path))
        parts = []
        for page in reader.pages:
            parts.append(page.extract_text() or '')
        txt = '\n'.join(parts)
        txt_path.write_text(txt)
        return {'ok': True, 'method':'pypdf', 'chars': len(txt)}
    except Exception as e:
        return {'ok': False, 'method':'none', 'chars': 0, 'error': str(e)}


def main():
    candidates = {}
    for q in QUERIES:
        for start in (0, 50):
            try:
                rows = fetch_arxiv(q, start=start, max_results=50)
            except Exception as e:
                print('QUERY ERROR', q, e, file=sys.stderr)
                continue
            for r in rows:
                k = r['id']
                if k not in candidates:
                    candidates[k] = r
                    candidates[k]['queries'] = [q]
                else:
                    if q not in candidates[k]['queries']:
                        candidates[k]['queries'].append(q)
            time.sleep(1)
    # score
    scored = []
    for r in candidates.values():
        s = score_record(r['title'], r['abstract'])
        rec = {**r, **s}
        scored.append(rec)
    # sort
    scored.sort(key=lambda x:(x['include'], x['score_R'], x['published'], x['id']), reverse=True)
    # save all candidates
    cand_path = META/'papers_arxiv_candidates.jsonl'
    with open(cand_path,'w') as f:
        for r in scored:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    included = [r for r in scored if r['include']]
    top = included[:100]
    # save top
    (META/'papers_top100.json').write_text(json.dumps({'generated_at':datetime.datetime.now().isoformat(),'count':len(top),'total_candidates':len(scored),'included_candidates':len(included),'top':top}, indent=2))
    with open(META/'papers_top100.csv','w',newline='') as f:
        fields=['rank','id','title','published','score_R','t_core','t_support','a_terms','n_terms','pdf_url','id_url','categories']
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        for i,r in enumerate(top,1):
            w.writerow({'rank':i,'id':r['id'],'title':r['title'],'published':r['published'],'score_R':r['score_R'],'t_core':r['t_core'],'t_support':r['t_support'],'a_terms':r['a_terms'],'n_terms':r['n_terms'],'pdf_url':r.get('pdf_url'),'id_url':r['id_url'],'categories':'|'.join(r.get('categories',[]))})

    # download + extract
    log_path = LOG/'paper_download_log.jsonl'
    with open(log_path,'w') as logf:
        for i,r in enumerate(top,1):
            pdf_url = r.get('pdf_url')
            safe_id = re.sub(r'[^A-Za-z0-9._-]+','_', r['id'])
            pdf_path = PDF_DIR/f'{i:03d}_{safe_id}.pdf'
            txt_path = EXT_DIR/f'{i:03d}_{safe_id}.txt'
            entry = {'rank':i,'id':r['id'],'title':r['title'],'pdf_url':pdf_url,'pdf_path':str(pdf_path)}
            if not pdf_url:
                entry.update({'status':'no_pdf_url'})
                logf.write(json.dumps(entry)+'\n'); continue
            try:
                req = urllib.request.Request(pdf_url, headers={'User-Agent':'energy-efficient-ai-research/1.0'})
                with urllib.request.urlopen(req, timeout=60) as resp:
                    data = resp.read()
                    content_type = resp.headers.get('Content-Type','')
                    status = getattr(resp,'status',200)
                pdf_path.write_bytes(data)
                sha = sha256_file(pdf_path)
                is_pdf = data[:4] == b'%PDF'
                entry.update({'status':'downloaded','http_status':status,'content_type':content_type,'bytes':len(data),'sha256':sha,'is_pdf_magic':is_pdf})
                if is_pdf:
                    ex = extract_pdf_text(pdf_path, txt_path)
                    entry.update({'extract':ex})
                else:
                    entry.update({'extract':{'ok':False,'method':'none','chars':0,'error':'not_pdf_magic'}})
            except Exception as e:
                entry.update({'status':'error','error':str(e)})
            logf.write(json.dumps(entry)+'\n')
            logf.flush()
            print(i, entry.get('status'), r['id'])
            time.sleep(1)
    print('DONE', len(top), 'top papers; candidates', len(scored), 'included', len(included))

if __name__ == '__main__':
    main()
