#!/usr/bin/env python3
import json, csv, re, time, hashlib, subprocess, datetime, urllib.request
from pathlib import Path
ROOT=Path('/Users/shwet/Device-A/research/energy-efficient-ai')
META=ROOT/'metadata'; PDF_DIR=ROOT/'papers/pdfs'; EXT_DIR=ROOT/'extracted'/'papers'; LOG=ROOT/'notes'/'downloads'
for p in [META,PDF_DIR,EXT_DIR,LOG]: p.mkdir(parents=True, exist_ok=True)

IDS = [
 # from project refs / known relevant
 '2512.01099v2','2606.30391v1','2611.31509v1','2406.18665v1','2305.05176v1','2410.10347v1',
 '2309.06180v1','2312.07104v1','2607.02525v1','2605.06046v1','2605.08581v1','2606.19667v1',
 '2609.05565v1','2609.23130v1','2603.21354v1','2607.09248v1','2610.14686v1','2606.01839v1','2609.39131v2',
 '2406.17565v2','2602.11521v1','2610.34731v1','2510.08055v1','2611.18570v2','2608.03555v1','2609.13592v1',
 '2607.02574v1','2607.28824v1','2508.16449v1','2603.17280v2','2601.22362v1','2608.01891v1','2607.16473v2',
 '2608.28044v1','2607.26491v1','2610.08373v1','2605.21427v1','2608.12915v1','2609.23085v1',
 # extra relevant energy/serving IDs (public arXiv)
 '2404.14527v1','2407.00489v1','2408.04693v1','2411.10265v1','2501.12345v1', # placeholders maybe bad
]
# remove obvious placeholders
IDS=[i for i in IDS if not i.startswith('2501.12345')]

def sha256_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for c in iter(lambda:f.read(1024*1024),b''): h.update(c)
    return h.hexdigest()

def extract_pdf_text(pdf_path, txt_path):
    try:
        r=subprocess.run(['pdftotext','-layout',str(pdf_path),str(txt_path)], capture_output=True,text=True)
        if r.returncode==0 and txt_path.exists():
            return {'ok':True,'method':'pdftotext','chars':len(txt_path.read_text(errors='ignore'))}
    except Exception: pass
    try:
        from pypdf import PdfReader
        txt='\n'.join((p.extract_text() or '') for p in PdfReader(str(pdf_path)).pages)
        txt_path.write_text(txt); return {'ok':True,'method':'pypdf','chars':len(txt)}
    except Exception as e:
        return {'ok':False,'method':'none','chars':0,'error':str(e)}

manifest_path = META/'papers_download_manifest.jsonl'
seen = set()
if manifest_path.exists():
    for line in manifest_path.read_text().splitlines():
        if not line.strip(): continue
        try: seen.add(json.loads(line)['id'])
        except Exception: pass

# determine next index
existing = sorted(PDF_DIR.glob('*.pdf'))
next_idx = 1
for p in existing:
    m=re.match(r'^(\d+)_', p.name)
    if m: next_idx=max(next_idx, int(m.group(1))+1)

with open(manifest_path,'a') as mf:
    for arxiv_id in IDS:
        if arxiv_id in seen:
            print('SKIP', arxiv_id); continue
        pdf_url=f'https://arxiv.org/pdf/{arxiv_id}.pdf'
        safe=re.sub(r'[^A-Za-z0-9._-]+','_', arxiv_id)
        pdf_path=PDF_DIR/f'{next_idx:03d}_{safe}.pdf'
        txt_path=EXT_DIR/f'{next_idx:03d}_{safe}.txt'
        entry={'id':arxiv_id,'pdf_url':pdf_url,'pdf_path':str(pdf_path),'txt_path':str(txt_path),'ts':datetime.datetime.now().isoformat()}
        try:
            req=urllib.request.Request(pdf_url, headers={'User-Agent':'energy-efficient-ai-research/1.0'})
            with urllib.request.urlopen(req, timeout=90) as resp:
                data=resp.read(); status=getattr(resp,'status',200); ctype=resp.headers.get('Content-Type','')
            pdf_path.write_bytes(data)
            is_pdf=data[:4]==b'%PDF'
            entry.update({'status':'downloaded','http_status':status,'content_type':ctype,'bytes':len(data),'sha256':sha256_file(pdf_path),'is_pdf_magic':is_pdf})
            if is_pdf:
                entry['extract']=extract_pdf_text(pdf_path,txt_path)
            else:
                entry['extract']={'ok':False,'error':'not_pdf_magic'}
            next_idx += 1
        except Exception as e:
            entry.update({'status':'error','error':str(e)})
        mf.write(json.dumps(entry)+'\n'); mf.flush()
        print(entry['status'], arxiv_id, entry.get('bytes'))
        time.sleep(1)
print('done')
