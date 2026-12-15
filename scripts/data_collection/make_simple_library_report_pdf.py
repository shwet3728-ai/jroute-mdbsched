#!/usr/bin/env python3
import json, datetime
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem, KeepTogether
from reportlab.lib.enums import TA_CENTER, TA_LEFT

ROOT = Path(__file__).resolve().parents[2]
manifest=json.loads((ROOT/'data/metadata/papers_download_manifest.json').read_text())
patents=json.loads((ROOT/'data/data/metadata/patents_top100_seed.json').read_text())
out=ROOT/'notes/downloads/papers-patents-library-report.pdf'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='T',fontName='Helvetica-Bold',fontSize=14,leading=17,alignment=TA_CENTER,spaceAfter=4))
styles.add(ParagraphStyle(name='Sub',fontName='Helvetica',fontSize=8.5,leading=10.5,alignment=TA_CENTER,spaceAfter=8,textColor=colors.HexColor('#444444')))
styles.add(ParagraphStyle(name='H',fontName='Helvetica-Bold',fontSize=10.5,leading=13,spaceBefore=5,spaceAfter=3,textColor=colors.HexColor('#1f4e79')))
styles.add(ParagraphStyle(name='B',fontName='Helvetica',fontSize=8.3,leading=10.2,spaceAfter=3,alignment=TA_LEFT))
styles.add(ParagraphStyle(name='Small',fontName='Helvetica',fontSize=7.2,leading=8.8,spaceAfter=2,alignment=TA_LEFT))
styles.add(ParagraphStyle(name='Cell',fontName='Helvetica',fontSize=6.5,leading=7.8))
styles.add(ParagraphStyle(name='CellHdr',fontName='Helvetica-Bold',fontSize=6.5,leading=7.8,textColor=colors.white))

story=[]
story.append(Paragraph('Energy-Efficient LLM Inference/Serving - Papers & Patents Library Report',styles['T']))
story.append(Paragraph(f"Generated: {datetime.datetime.now().isoformat(timespec='seconds')} | Location: {ROOT} | Status: partial/validated download (honest)",styles['Sub']))
story.append(Paragraph('1. What was requested',styles['H']))
for t in [
    'Download top 100 related research papers and top 100 patents; save in project location.',
    'Extract all text from each PDF/docs (target 200 files) and create a simple PDF.',
    'Save every related information found with validation (not random).',
    'Mathematical validation where possible.',
]:
    story.append(Paragraph(f'• {t}',styles['B']))
story.append(Paragraph('2. What was completed (actual)',styles['H']))
rows=manifest['rows']
valid=[r for r in rows if r['validation_status']=='validated_relevant']
review=[r for r in rows if r['validation_status']!='validated_relevant']
story.append(Paragraph(f"• Paper PDFs downloaded (arXiv, open access): <b>{len(rows)}</b>. Text extracted: <b>{sum(1 for r in rows if r['text_extracted'])}</b>. Validated relevant by explicit rule: <b>{len(valid)}</b>. Needs manual review (score/title heuristic): <b>{len(review)}</b>.",styles['B']))
story.append(Paragraph(f"• Patent candidates documented with source URLs (Google Patents/public records): <b>{len(patents)}</b>. Patent PDFs downloaded: <b>0</b> (not bulk-downloaded in this run; URLs/metadata saved for validated follow-up).",styles['B']))
story.append(Paragraph("• Total PDF files currently in data/literature/pdfs: 52 (2 invalid off-topic IDs moved to data/literature/pdfs_invalid). Extracted text files in data/literature/extracted_text: 52.",styles['B']))
story.append(Paragraph("• Not completed: 100 papers + 100 patents downloaded as PDFs (200). Reason: arXiv rate limits (HTTP 429), access/paywall/host restrictions, and time. No random files added.",styles['B']))

story.append(Paragraph('3. Mathematical/explicit validation rule (papers)',styles['H']))
story.append(Paragraph('Relevance score: R(d)=3*T_core(d)+2*T_support(d)+1*A_terms(d)-3*N_terms(d). Include if R(d) >= 4 and text contains LLM/inference/serving term and energy/power term. Core groups: LLM inference/serving, energy/power, routing/selection, KV cache, memory locality/data movement, scheduling/batching/placement. Support groups: GPU/datacenter, latency/SLO, profiling/measurement, quantization/efficiency, hardware memory. Negative groups: training-only, non-AI energy/grid. File validation: PDF magic (%PDF), SHA256, byte size, extracted text chars > 200.',styles['Small']))

story.append(Paragraph('4. Downloaded papers (validated/reviewed list)',styles['H']))
# table
header=['#','arXiv ID','R','Status','Title (extracted guess)']
data=[[Paragraph(h,styles['CellHdr']) for h in header]]
for r in rows[:52]:
    status='OK' if r['validation_status']=='validated_relevant' else 'REVIEW'
    data.append([Paragraph(str(r['rank']),styles['Cell']), Paragraph(r['arxiv_id'],styles['Cell']), Paragraph(str(r['score_R']),styles['Cell']), Paragraph(status,styles['Cell']), Paragraph((r['title_guess'] or '')[:120],styles['Cell'])])
tbl=Table(data,colWidths=[10*mm,24*mm,8*mm,14*mm,118*mm],repeatRows=1)
tbl.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#2c5f8a')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7fa')]),('FONTSIZE',(0,0),(-1,-1),6.5),('VALIGN',(0,0),(-1,-1),'TOP'),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#bbbbbb')),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#888888')),('TOPPADDING',(0,0),(-1,-1),1.5),('BOTTOMPADDING',(0,0),(-1,-1),1.5)]))
story.append(tbl)

story.append(Spacer(1,4))
story.append(Paragraph('5. Patent candidates (source-validated metadata, no random entries)',styles['H']))
pdata=[[Paragraph(h,styles['CellHdr']) for h in ['ID','Year','Status','Title / relation']]]
for p in patents:
    txt=f"<b>{p['title']}</b><br/>Why related: {p['why_related']}<br/>URL: {p['source_url']}"
    pdata.append([Paragraph(p['id'],styles['Cell']), Paragraph(str(p.get('year','')),styles['Cell']), Paragraph(p.get('status',''),styles['Cell']), Paragraph(txt,styles['Cell'])])
pt=Table(pdata,colWidths=[28*mm,12*mm,16*mm,118*mm],repeatRows=1)
pt.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#2c5f8a')),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#f5f7fa')]),('VALIGN',(0,0),(-1,-1),'TOP'),('INNERGRID',(0,0),(-1,-1),0.25,colors.HexColor('#bbbbbb')),('BOX',(0,0),(-1,-1),0.5,colors.HexColor('#888888')),('TOPPADDING',(0,0),(-1,-1),1.5),('BOTTOMPADDING',(0,0),(-1,-1),1.5)]))
story.append(pt)

story.append(Spacer(1,4))
story.append(Paragraph('6. Files saved (evidence)',styles['H']))
for p in [
    'data/metadata/papers_download_manifest.csv/.json (paper scores, hashes, sizes, text chars, status)',
    'data/data/metadata/patents_top100_seed.json (patent candidate metadata + source URLs)',
    'data/literature/pdfs/*.pdf and data/literature/extracted_text/*.txt (downloaded + extracted)',
    'notes/download-validation-plan.md and notes/downloads/* logs',
    'scripts/collect_arxiv_papers*.py, scripts/download_arxiv_ids.py, scripts/build_paper_manifest_v2.py',
]:
    story.append(Paragraph(f'• {p}',styles['Small']))

story.append(Paragraph('<i>Honest note: This report does not claim 200 downloaded/validated PDFs. It records exactly what was downloaded, extracted, validated, and blocked.</i>',styles['Small']))

doc=SimpleDocTemplate(str(out),pagesize=A4,leftMargin=12*mm,rightMargin=12*mm,topMargin=12*mm,bottomMargin=12*mm)
doc.build(story)
print(out)
