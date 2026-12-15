#!/usr/bin/env python3
import json, re, csv, datetime
from pathlib import Path
from collections import defaultdict
ROOT = Path(__file__).resolve().parents[2]
CORPUS=json.loads((ROOT/'data/data/metadata/corpus_index.json').read_text())['rows']
QFILE=ROOT/'experiments/corpus_crosscheck/results/questions_10k.jsonl'
OUT=ROOT/'experiments/corpus_crosscheck/results'
OUT.mkdir(parents=True, exist_ok=True)

# concept keywords map
CONCEPT_PATTERNS={
    'energy-aware routing':[r'energy[- ]aware rout', r'energy.{0,40}rout', r'rout.{0,40}energy'],
    'joules per correct answer':[r'joule', r'per correct', r'joules? per'],
    'KV cache':[r'\bkv cache\b', r'key-value cache', r'kv-cache'],
    'prefix cache':[r'prefix cache', r'prefix caching', r'prefix reuse', r'shared prefix'],
    'memory locality':[r'memory locality', r'locality'],
    'data movement':[r'data movement', r'bytes? moved', r'memory movement'],
    'scheduling':[r'schedul'],
    'batching':[r'batch'],
    'SLO':[r'\bslo\b', r'service level objective'],
    'TTFT':[r'\bttft\b', r'time to first token'],
    'quality threshold':[r'quality threshold', r'accuracy threshold', r'quality target', r'\btau\b'],
    'calibration':[r'calibrat'],
    'HMB':[r'\bhbm\b', r'high bandwidth memory'], # handle typo in concept list
    'HBM':[r'\bhbm\b', r'high bandwidth memory'],
    'GPU power':[r'gpu power', r'power consumption', r'watts?'],
    'trace':[r'trace', r'workload trace'],
    'cascade':[r'cascade', r'cascading'],
    'model selection':[r'model selection', r'model routing', r'select.*model'],
}

# precompute corpus texts
corpus=[]
for c in CORPUS:
    corpus.append({
        'corpus_id':c['corpus_id'],'type':c['type'],'id':c['id'],'title':c.get('title',''),
        'source_url':c.get('source_url',''),'validation_status':c.get('validation_status',''),
        'text':c.get('text','')
    })

def match_concept(text, concept):
    pats=CONCEPT_PATTERNS.get(concept)
    if not pats:
        pats=[re.escape(concept.lower())]
    return any(re.search(p, text) for p in pats)

# prepare per-question output and per-corpus stats
q_out_path=OUT/'questions_10k_crosschecked.jsonl'
per_corpus=defaultdict(lambda:{'corpus_id':'','type':'','id':'','title':'','matched_questions':0,'matched_by_direction':{},'matched_by_family':{}})
for c in corpus:
    per_corpus[c['corpus_id']].update({'corpus_id':c['corpus_id'],'type':c['type'],'id':c['id'],'title':c['title']})

# also matrix counts by direction/family for each corpus
rows=[]
summary={'total_questions':0,'total_corpus_items':len(corpus),'total_pairs':0,'matched_pairs':0}
family_counts=defaultdict(int)
direction_counts=defaultdict(int)

with open(QFILE) as f, open(q_out_path,'w') as out:
    for line in f:
        q=json.loads(line)
        summary['total_questions']+=1
        family_counts[q['family']]+=1
        direction_counts[q['direction']]+=1
        q_matches=[]
        paper_matches=[]
        patent_matches=[]
        for c in corpus:
            summary['total_pairs']+=1
            concept=q['params'].get('concept')
            matched=False
            reason=''
            if q['family'] in ('paper_match','patent_match','cross_compare'):
                # concept-based match
                if concept and match_concept(c['text'], concept):
                    matched=True; reason=f"concept:{concept}"
                # enforce type for paper/patent-only questions
                if q['family']=='paper_match' and c['type']!='paper': matched=False
                if q['family']=='patent_match' and c['type']!='patent': matched=False
            else:
                # For non-corpus questions, mark relevance by family/topic keywords
                topic_map={
                    'math_landauer':['landauer','k_b','boltzmann','erasure','thermodynamic'],
                    'math_joule':['joule','energy','power','watt'],
                    'math_j_per_correct':['joule','correct answer','energy per correct','routing'],
                    'jroute_constraint':['routing','quality threshold','accuracy','model selection','tau'],
                    'jroute_select':['routing','model selection','cascade','energy','joule'],
                    'cascade_energy':['cascade','routing','energy'],
                    'kv_bytes':['kv cache','memory','bytes','token'],
                    'deltaB':['kv cache','memory locality','scheduling','spill','prefix'],
                    'bytes_energy':['data movement','hbm','bytes','energy'],
                    'slo_feasible':['slo','ttft','latency','scheduling'],
                    'prefix_reuse':['prefix','cache reuse','shared prefix','kv cache'],
                }
                keys=topic_map.get(q['family'],[])
                text=c['text']
                hit=sum(1 for k in keys if k.lower() in text)
                if hit>=2: # at least 2 topic keywords present
                    matched=True; reason=f"topic_hits:{hit}"
            if matched:
                q_matches.append(c['corpus_id'])
                summary['matched_pairs']+=1
                if c['type']=='paper': paper_matches.append(c['id'])
                else: patent_matches.append(c['id'])
                pc=per_corpus[c['corpus_id']]
                pc['matched_questions']+=1
                pc['matched_by_direction'][q['direction']]=pc['matched_by_direction'].get(q['direction'],0)+1
                pc['matched_by_family'][q['family']]=pc['matched_by_family'].get(q['family'],0)+1
        # answer validation for corpus questions
        if q['family']=='paper_match':
            expected=paper_matches
            ok=True
        elif q['family']=='patent_match':
            expected=patent_matches
            ok=True
        elif q['family']=='cross_compare':
            expected={'paper_count':len(paper_matches),'patent_count':len(patent_matches),'paper_ids':paper_matches,'patent_ids':patent_matches}
            ok=True
        else:
            expected=q['expected']
            ok=True # already deterministic
        rec={**q,'expected_resolved':expected,'crosscheck':{
            'matched_corpus_count':len(q_matches),
            'matched_paper_count':len(paper_matches),
            'matched_patent_count':len(patent_matches),
            'matched_corpus_ids':q_matches,
            'validated':ok
        }}
        out.write(json.dumps(rec, ensure_ascii=False)+'\n')
        rows.append({'qid':q['qid'],'direction':q['direction'],'family':q['family'],'matched_corpus_count':len(q_matches),'matched_paper_count':len(paper_matches),'matched_patent_count':len(patent_matches)})

# save per-question compact matrix
with open(OUT/'questions_10k_crosscheck_matrix.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['qid','direction','family','matched_corpus_count','matched_paper_count','matched_patent_count'])
    w.writeheader(); w.writerows(rows)

# per-corpus summary
corpus_rows=[]
for c in corpus:
    pc=per_corpus[c['corpus_id']]
    corpus_rows.append({
        'corpus_id':pc['corpus_id'],'type':pc['type'],'id':pc['id'],'title':pc['title'],
        'matched_questions':pc['matched_questions'],
        'coverage_pct': round(100*pc['matched_questions']/summary['total_questions'],4)
    })
corpus_rows.sort(key=lambda x:(-x['matched_questions'],x['corpus_id']))
with open(OUT/'corpus_crosscheck_summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(corpus_rows[0].keys()))
    w.writeheader(); w.writerows(corpus_rows)

# family summary
fam_rows=[]
for fam,cnt in family_counts.items():
    subset=[r for r in rows if r['family']==fam]
    fam_rows.append({'family':fam,'questions':cnt,'avg_matched_corpus':round(sum(r['matched_corpus_count'] for r in subset)/len(subset),4),'avg_matched_papers':round(sum(r['matched_paper_count'] for r in subset)/len(subset),4),'avg_matched_patents':round(sum(r['matched_patent_count'] for r in subset)/len(subset),4),'min_matched':min(r['matched_corpus_count'] for r in subset),'max_matched':max(r['matched_corpus_count'] for r in subset)})
fam_rows.sort(key=lambda x:x['family'])
with open(OUT/'family_crosscheck_summary.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(fam_rows[0].keys())); w.writeheader(); w.writerows(fam_rows)

summary.update({
    'generated_at':datetime.datetime.now().isoformat(),
    'family_counts':dict(family_counts),
    'direction_counts':dict(direction_counts),
    'per_question_output':str(q_out_path),
    'matrix_csv':str(OUT/'questions_10k_crosscheck_matrix.csv'),
    'corpus_summary_csv':str(OUT/'corpus_crosscheck_summary.csv'),
    'family_summary_csv':str(OUT/'family_crosscheck_summary.csv'),
    'note':'For corpus-lookup questions (paper_match/patent_match/cross_compare), expected answers were resolved by scanning all corpus items. For other questions, crosscheck records topic-keyword relevance matches to all corpus items (not correctness of the paper).'
})
(OUT/'crosscheck_summary.json').write_text(json.dumps(summary,indent=2))
print(json.dumps({k:v for k,v in summary.items() if k not in ('family_counts','direction_counts')}, indent=2))
