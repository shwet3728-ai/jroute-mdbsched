#!/usr/bin/env python3
"""Slower arXiv collector with backoff + larger query set."""
from __future__ import annotations
import urllib.request, urllib.parse, xml.etree.ElementTree as ET
import json, csv, re, time, hashlib, sys, datetime, subprocess
from pathlib import Path
ROOT = Path('/Users/shwet/Device-A/research/energy-efficient-ai')
META = ROOT/'metadata'; PDF_DIR = ROOT/'papers'/'pdfs'; EXT_DIR = ROOT/'extracted'/'papers'; LOG = ROOT/'notes'/'downloads'
for p in [META,PDF_DIR,EXT_DIR,LOG]: p.mkdir(parents=True, exist_ok=True)

QUERIES = [
    'all:"LLM inference" AND all:"energy"',
    'all:"LLM serving" AND all:"energy"',
    'all:"large language model inference" AND all:"power consumption"',
    'all:"LLM inference" AND all:"joules"',
    'all:"energy-aware LLM serving"',
    'all:"power-aware LLM inference"',
    'all:"LLM routing" AND all:"energy"',
    'all:"model routing" AND all:"inference energy"',
    'all:"cascade routing" AND all:"LLM energy"',
    'all:"LLM scheduling" AND all:"energy"',
    'all:"KV cache" AND all:"energy" AND all:"LLM"',
    'all:"KV cache scheduling" AND all:"inference"',
    'all:"prefix caching" AND all:"LLM serving"',
    'all:"memory locality" AND all:"LLM inference"',
    'all:"data movement" AND all:"LLM inference"',
    'all:"HBM" AND all:"LLM inference energy"',
    'all:"LLM serving" AND all:"carbon"',
    'all:"GPU inference" AND all:"LLM energy"',
    'all:"disaggregated LLM serving" AND all:"energy"',
    'all:"batching" AND all:"LLM serving energy"',
    'all:"SLO-aware LLM serving energy"',
    'all:"request routing LLM energy latency"',
    'all:"model selection energy accuracy LLM"',
    'all:"speculative decoding energy"',
    'all:"quantization LLM inference energy"',
]
SEED_IDS = [
    '2609.23085v1','2512.01099v2','2606.30391v1','2611.31509v1','2406.18665v1','2305.05176v1','2410.10347v1',
    '2309.06180v1','2312.07104v1','2607.02525v1','2605.06046v1','2605.08581v1','2606.19667v1','2508.09173v1',
    '2609.05565v1','2609.23130v1','2603.21354v1','2607.09248v1','2610.14686v1','2606.01839v1','2609.39131v1',
    '2406.17565v2','2602.11521v1','2610.34731v1','2510.08055v1','2611.18570v2','2608.03555v1','2609.13592v1',
    '2607.02574v1','2607.28824v1','2508.16449v1','2603.17280v2','2601.22362v1','2608.01891v1','2607.16473v2',
    '2608.28044v1','2607.26491v1','2610.08373v1','2605.21427v1','2608.12915v1'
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
NEG_GROUPS = {'training_only':[r'\\btraining\\b'],'non_ai_energy':[r'power grid',r'smart grid',r'wind turbine',r'battery health']}

def norm(s): return re.sub(r'\\s+',' ',(s or '')).strip()
def has_group(text,pats):
    t=text.lower(); return any(re.search(p,t) for p in pats)
def score_record(title,abstract):
    title_l=(title or '').lower(); abs_l=(abstract or '').lower(); both=title_l+'\n'+abs_l
    t_core=sum(1 for p in CORE_GROUPS.values() if has_group(title_l,p))
    t_sup=sum(1 for p in SUPPORT_GROUPS.values() if has_group(title_l,p))
    a_terms=sum(1 for p in {**CORE_GROUPS,**SUPPORT_GROUPS}.values() if has_group(abs_l,p))
    n_terms=sum(1 for p in NEG_GROUPS.values() if has_group(both,p))
    has_llm=has_group(both,CORE_GROUPS['llm_inference_serving'])
    has_energy=has_group(both,CORE_GROUPS['energy_power'])
    R=3*t_core+2*t_sup+1*a_terms-3*n_terms
    include=(R>=4 and has_llm and has_energy)
    return {'score_R':R,'t_core':t_core,'t_support':t_sup,'a_terms':a_terms,'n_terms':n_terms,'has_llm_inference_serving':has_llm,'has_energy_power':has_energy,'include':include}

def fetch_url(url, timeout=45):
    req=urllib.request.Request(url, headers={'User-Agent':'energy-efficient-ai-research/1.0 (academic; mailto:local@example.com)'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), getattr(r,'status',200), r.headers.get('Content-Type','')

def fetch_arxiv(query,start=0,max_results=25):
    base='http://export.arxiv.org/api/query?'
    params={'search_query':query,'start':start,'max_results':max_results,'sortBy':'relevance','sortOrder':'descending'}
    url=base+urllib.parse.urlencode(params)
    xml,_,_ = fetch_url(url)
    ns={'a':'http://www.w3.org/2005/Atom'}
    root=ET.fromstring(xml)
    out=[]
    for e in root.findall('a:entry',ns):
        title=norm(e.findtext('a:title',default='',namespaces=ns))
        abstract=norm(e.findtext('a:summary',default='',namespaces=ns))
        id_url=norm(e.findtext('a:id',default='',namespaces=ns))
        published=norm(e.findtext('a:published',default='',namespaces=ns))
        updated=norm(e.findtext('a:updated',default='',namespaces=ns))
        authors=[norm(a.findtext('a:name',default='',namespaces=ns)) for a in e.findall('a:author',ns)]
        cats=[c.attrib.get('term','') for c in e.findall('a:category',ns)]
        pdf_url=None
        for link in e.findall('a:link',ns):
            if link.attrib.get('title')=='pdf' or link.attrib.get('type')=='application/pdf': pdf_url=link.attrib.get('href')
        arxiv_id=id_url.rsplit('/',1)[-1]
        out.append({'source':'arxiv','id':arxiv_id,'id_url':id_url,'title':title,'abstract':abstract,'published':published,'updated':updated,'authors':authors,'categories':cats,'pdf_url':pdf_url,'query':query})
    return out

def fetch_arxiv_by_ids(ids):
    # arXiv API id_list
    out=[]
    for i in range(0,len(ids),20):
        chunk=ids[i:i+20]
        url='http://export.arxiv.org/api/query?id_list='+urllib.parse.quote(','.join(chunk))
        try:
            xml,_,_=fetch_url(url)
        except Exception as e:
            print('ID FETCH ERROR',e,file=sys.stderr); time.sleep(5); continue
        ns={'a':'http://www.w3.org/2005/Atom'}; root=ET.fromstring(xml)
        for e in root.findall('a:entry',ns):
            title=norm(e.findtext('a:title',default='',namespaces=ns))
            abstract=norm(e.findtext('a:summary',default='',namespaces=ns))
            id_url=norm(e.findtext('a:id',default='',namespaces=ns))
            published=norm(e.findtext('a:published',default='',namespaces=ns))
            updated=norm(e.findtext('a:updated',default='',namespaces=ns))
            authors=[norm(a.findtext('a:name',default='',namespaces=ns)) for a in e.findall('a:author',ns)]
            cats=[c.attrib.get('term','') for c in e.findall('a:category',ns)]
            pdf_url=None
            for link in e.findall('a:link',ns):
                if link.attrib.get('title')=='pdf' or link.attrib.get('type')=='application/pdf': pdf_url=link.attrib.get('href')
            arxiv_id=id_url.rsplit('/',1)[-1]
            out.append({'source':'arxiv','id':arxiv_id,'id_url':id_url,'title':title,'abstract':abstract,'published':published,'updated':updated,'authors':authors,'categories':cats,'pdf_url':pdf_url,'query':'seed_id'})
        time.sleep(3)
    return out

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''): h.update(chunk)
    return h.hexdigest()

def extract_pdf_text(pdf_path, txt_path):
    try:
        r=subprocess.run(['pdftotext','-layout',str(pdf_path),str(txt_path)], capture_output=True,text=True)
        if r.returncode==0 and txt_path.exists():
            txt=txt_path.read_text(errors='ignore')
            return {'ok':True,'method':'pdftotext','chars':len(txt)}
    except Exception: pass
    try:
        from pypdf import PdfReader
        reader=PdfReader(str(pdf_path)); txt='\n'.join((p.extract_text() or '') for p in reader.pages)
        txt_path.write_text(txt); return {'ok':True,'method':'pypdf','chars':len(txt)}
    except Exception as e:
        return {'ok':False,'method':'none','chars':0,'error':str(e)}

def main():
    candidates={}
    # seed ids
    for r in fetch_arxiv_by_ids(SEED_IDS):
        candidates[r['id']]={**r,'queries':['seed_id']}
    # queries
    for qi,q in enumerate(QUERIES,1):
        for start in (0,25,50):
            ok=False
            for attempt in range(4):
                try:
                    rows=fetch_arxiv(q,start=start,max_results=25)
                    ok=True
                    break
                except Exception as e:
                    wait=5*(attempt+1)
                    print(f'QUERY ERROR attempt={attempt+1} wait={wait}s q={q} err={e}', file=sys.stderr)
                    time.sleep(wait)
            if not ok: continue
            for r in rows:
                k=r['id']
                if k not in candidates: candidates[k]={**r,'queries':[q]}
                elif q not in candidates[k]['queries']: candidates[k]['queries'].append(q)
            time.sleep(4)
        print(f'QUERY_DONE {qi}/{len(QUERIES)} candidates={len(candidates)}')
    scored=[]
    for r in candidates.values():
        s=score_record(r.get('title',''),r.get('abstract',''))
        scored.append({**r,**s})
    scored.sort(key=lambda x:(x['include'],x['score_R'],x['published'],x['id']), reverse=True)
    (META/'papers_arxiv_candidates.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in scored))
    included=[r for r in scored if r['include']]
    top=included[:100]
    (META/'papers_top100.json').write_text(json.dumps({'generated_at':datetime.datetime.now().isoformat(),'total_candidates':len(scored),'included_candidates':len(included),'top_n':len(top),'top':top},indent=2))
    with open(META/'papers_top100.csv','w',newline='') as f:
        fields=['rank','id','title','published','score_R','t_core','t_support','a_terms','n_terms','pdf_url','id_url','categories','queries']
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
        for i,r in enumerate(top,1):
            w.writerow({'rank':i,'id':r['id'],'title':r['title'],'published':r.get('published'),'score_R':r['score_R'],'t_core':r['t_core'],'t_support':r['t_support'],'a_terms':r['a_terms'],'n_terms':r['n_terms'],'pdf_url':r.get('pdf_url'),'id_url':r.get('id_url'),'categories':'|'.join(r.get('categories',[])),'queries':' | '.join(r.get('queries',[]))})
    # download/extract
    log_path=LOG/'paper_download_log.jsonl'
    with open(log_path,'w') as logf:
        for i,r in enumerate(top,1):
            pdf_url=r.get('pdf_url'); safe_id=re.sub(r'[^A-Za-z0-9._-]+','_',r['id'])
            pdf_path=PDF_DIR/f'{i:03d}_{safe_id}.pdf'; txt_path=EXT_DIR/f'{i:03d}_{safe_id}.txt'
            entry={'rank':i,'id':r['id'],'title':r['title'],'pdf_url':pdf_url,'pdf_path':str(pdf_path)}
            if not pdf_url:
                entry['status']='no_pdf_url'; logf.write(json.dumps(entry)+'\n'); continue
            try:
                data,status,ctype = fetch_url(pdf_url,timeout=90)
                pdf_path.write_bytes(data)
                entry.update({'status':'downloaded','http_status':status,'content_type':ctype,'bytes':len(data),'sha256':sha256_file(pdf_path),'is_pdf_magic':data[:4]==b'%PDF'})
                if data[:4]==b'%PDF':
                    entry['extract']=extract_pdf_text(pdf_path,txt_path)
                else:
                    entry['extract']={'ok':False,'method':'none','chars':0,'error':'not_pdf_magic'}
            except Exception as e:
                entry.update({'status':'error','error':str(e)})
            logf.write(json.dumps(entry)+'\n'); logf.flush(); print(i, entry.get('status'), r['id']); time.sleep(2)
    print('DONE top=',len(top),'included=',len(included),'candidates=',len(scored))

if __name__=='__main__': main()
