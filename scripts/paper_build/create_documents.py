#!/usr/bin/env python3
"""Create DOCX versions of research paper and patent draft from Markdown sources."""
import re
from pathlib import Path
from docx import Document
from docx.shared import Pt

def md_to_docx(md_path, docx_path):
    md = Path(md_path).read_text(encoding='utf-8')
    lines = md.splitlines()
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)
    def add_text_with_bold(p, text):
        parts = re.split(r'(\*\*[^*]+\*\*)', text)
        for seg in parts:
            if not seg:
                continue
            is_bold = seg.startswith('**') and seg.endswith('**') and len(seg) > 4
            run_text = seg[2:-2] if is_bold else seg
            run_text = run_text.replace('`', '')
            run = p.add_run(run_text)
            run.bold = is_bold
    for line in lines:
        s = line.strip()
        if not s:
            doc.add_paragraph(); continue
        if line.startswith('# '):
            doc.add_heading(line[2:], level=1); continue
        if line.startswith('## '):
            doc.add_heading(line[3:], level=2); continue
        if line.startswith('### '):
            doc.add_heading(line[4:], level=3); continue
        if s == '---':
            doc.add_paragraph(); continue
        if line.startswith('|'):
            continue
        lstyle = None
        body = line
        m = re.match(r'^\s*[-•]\s+', line)
        if m:
            lstyle = 'List Bullet'
            body = re.sub(r'^\s*[-•]\s+', '', line)
        else:
            m = re.match(r'^\s*\d+\.\s+', line)
            if m:
                lstyle = 'List Number'
                body = re.sub(r'^\s*\d+\.\s+', '', line)
        if lstyle and '**' not in body:
            doc.add_paragraph(body, style=lstyle); continue
        p = doc.add_paragraph(style=lstyle) if lstyle else doc.add_paragraph()
        add_text_with_bold(p, body)
    doc.save(docx_path)
    print('saved', docx_path)

def md_to_pdf(md_path, pdf_path):
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib import colors
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
    md = Path(md_path).read_text(encoding='utf-8')
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='H1', fontName='Helvetica-Bold', fontSize=18, leading=22, spaceBefore=12, spaceAfter=6, textColor=colors.HexColor('#1a1a1a')))
    styles.add(ParagraphStyle(name='H2', fontName='Helvetica-Bold', fontSize=14, leading=18, spaceBefore=10, spaceAfter=4, textColor=colors.HexColor('#1f4e79')))
    styles.add(ParagraphStyle(name='H3', fontName='Helvetica-Bold', fontSize=12, leading=16, spaceBefore=8, spaceAfter=2, textColor=colors.HexColor('#1f4e79')))
    styles.add(ParagraphStyle(name='Body', fontName='Helvetica', fontSize=10, leading=14, spaceAfter=6, textColor=colors.HexColor('#333333')))
    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4, leftMargin=50, rightMargin=50, topMargin=50, bottomMargin=50)
    story = []
    for line in md.splitlines():
        s = line.strip()
        if not s:
            story.append(Spacer(1, 12)); continue
        if s == '---':
            story.append(Spacer(1, 14)); continue
        if line.startswith('# '):
            story.append(Paragraph(line[2:], styles['H1'])); story.append(Spacer(1, 4)); continue
        if line.startswith('## '):
            story.append(Paragraph(line[3:], styles['H2'])); story.append(Spacer(1, 2)); continue
        if line.startswith('### '):
            story.append(Paragraph(line[4:], styles['H3'])); story.append(Spacer(1, 2)); continue
        t = line
        t = t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        t = t.replace('`', '')
        t = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', t)
        if re.match(r'^\s*[-•]\s+', t):
            story.append(Paragraph('• ' + re.sub(r'^\s*[-•]\s+', '', t), styles['Body'])); continue
        if re.match(r'^\s*\d+\.\s+', t):
            story.append(Paragraph(t, styles['Body'])); continue
        story.append(Paragraph(t, styles['Body']))
    doc.build(story)
    print('saved', pdf_path)

if __name__ == '__main__':
    md_to_docx('/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.md', '/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.docx')
    md_to_pdf('/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.md', '/Users/shwet/Device-A/research/energy-efficient-ai/paper/research_paper.pdf')
    md_to_docx('/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.md', '/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.docx')
    md_to_pdf('/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.md', '/Users/shwet/Device-A/research/energy-efficient-ai/patent/patent_draft.pdf')
