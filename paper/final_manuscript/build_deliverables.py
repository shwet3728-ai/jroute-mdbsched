import re, json, datetime
from pathlib import Path
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether, ListFlowable, ListItem, PageBreak
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, NextPageTemplate, FrameBreak
from reportlab.lib.utils import simpleSplit
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION

root = Path('/Users/shwet/Device-A/research/energy-efficient-ai/paper/final_manuscript')
man = root/'manuscript'
sections_dir = man/'sections'
fig_dir = man/'figures'
pdf_out = root/'pdf'/'Energy_Efficient_LLM_Serving.pdf'
docx_out = root/'editable'/'Energy_Efficient_LLM_Serving.docx'

# --- helpers ---
def tex_to_plain(s):
    s = s.replace('~', ' ')
    # math placeholders
    replacements = [
        (r'\\mathrm\{([^}]*)\}', r'\1'),
        (r'\\mathbb\{E\}', 'E'),
        (r'\\mathbb\{I\}', 'I'),
        (r'\\hat\{([^}]*)\}', r'hat(\1)'),
        (r'\\mathrm\{([^}]*)\}', r'\1'),
        (r'\\text\{([^}]*)\}', r'\1'),
        (r'\\emph\{([^}]*)\}', r'\1'),
        (r'\\textbf\{([^}]*)\}', r'\1'),
        (r'\\textit\{([^}]*)\}', r'\1'),
        (r'\\cite\{[^}]*\}', '[ref]'),
        (r'\\ref\{[^}]*\}', '[fig/tab]'),
        (r'\\label\{[^}]*\}', ''),
        (r'\\%', '%'),
        (r'\\_', '_'),
        (r'\\#', '#'),
        (r'\\&', '&'),
        (r'\\times', 'x'),
        (r'\\cdot', '*'),
        (r'\\le', '<='),
        (r'\\ge', '>='),
        (r'\\neq', '!='),
        (r'\\approx', '~'),
        (r'\\sim', '~'),
        (r'\\mid', '|'),
        (r'\\in', 'in'),
        (r'\\to', '->'),
        (r'\\left', ''),
        (r'\\right', ''),
        (r'\\min', 'min'),
        (r'\\max', 'max'),
        (r'\\arg\\min', 'argmin'),
        (r'\\arg\\max', 'argmax'),
        (r'\\sum', 'sum'),
        (r'\\tau', 'tau'),
        (r'\\pi', 'pi'),
        (r'\\alpha', 'alpha'),
        (r'\\delta', 'delta'),
        (r'\\Delta', 'Delta'),
        (r'\\,', ' '),
        (r'\\;', ' '),
        (r'\\quad', ' '),
        (r'\\qquad', ' '),
        (r'\\ ', ' '),
    ]
    for a,b in replacements:
        s=re.sub(a,b,s)
    # remove remaining commands with braces
    s=re.sub(r'\\[a-zA-Z]+\*?\{([^{}]*)\}', r'\1', s)
    s=re.sub(r'\\[a-zA-Z]+\*?', '', s)
    s=s.replace('{','').replace('}','')
    s=re.sub(r'\s+',' ', s).strip()
    return s

def clean_inline(s):
    s = s.replace('\\%', '%').replace('\\_', '_').replace('\\&', '&').replace('~', ' ')
    s = re.sub(r'\\textbf\{([^}]*)\}', r'<b>\1</b>', s)
    s = re.sub(r'\\emph\{([^}]*)\}', r'<i>\1</i>', s)
    s = re.sub(r'\\textit\{([^}]*)\}', r'<i>\1</i>', s)
    s = re.sub(r'\\mathrm\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\text\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\cite\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\ref\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\label\{[^}]*\}', '', s)
    # simple math markers for reportlab
    s = s.replace('$', '')
    s = re.sub(r'\\arg\\min_\{([^}]*)\}', r'argmin_{\1}', s)
    s = re.sub(r'\\arg\\max_\{([^}]*)\}', r'argmax_{\1}', s)
    repl = [('\\mathbb{E}','E'),('\\mathbb{I}','I'),('\\ge','>='),('\\le','<='),('\\approx','~'),
            ('\\times','x'),('\\cdot','*'),('\\mid','|'),('\\in',' in '),('\\to','->'),('\\neq','!='),
            ('\\tau','tau'),('\\pi','pi'),('\\alpha','alpha'),('\\delta','delta'),('\\Delta','Delta'),
            ('\\sum_{i=1}^{k}','sum_{i=1}^{k}'),('\\quad',' '),('\\qquad',' '),('\\,',' '),('\\;',' '),('\\left',''),('\\right','')]
    for a,b in repl: s=s.replace(a,b)
    s = re.sub(r'\\hat\{([^}]*)\}', r'\1_hat', s)
    s = re.sub(r'\\frac\{([^}]*)\}\{([^}]*)\}', r'(\1)/(\2)', s)
    s = re.sub(r'\\[a-zA-Z]+\*?', '', s)
    s=s.replace('{','').replace('}','')
    s=re.sub(r'\s+',' ',s).strip()
    return s

def clean_docx_text(s):
    s = clean_inline(s)
    s = s.replace('<b>','').replace('</b>','').replace('<i>','').replace('</i>','')
    return s

# read sections
section_files = [
    ('Abstract','abstract.tex',False),
    ('I. Introduction','introduction.tex',True),
    ('II. Background and Physical Foundations','background.tex',True),
    ('III. Related Work','related_work.tex',True),
    ('IV. Problem Formulation','problem_formulation.tex',True),
    ('V. Proposed System Architecture','architecture.tex',True),
    ('VI. Mathematical Model and Algorithms','mathematical_model.tex',True),
    ('VII. Implementation and Experimental Methodology','implementation.tex',True),
    ('VIII. Experimental Results','results.tex',True),
    ('IX. Discussion','discussion.tex',True),
    ('X. Limitations and Future Work','limitations.tex',True),
    ('XI. Conclusion','conclusion.tex',True),
]
section_texts = []
for title, fn, is_section in section_files:
    p = sections_dir/fn
    section_texts.append((title, p.read_text() if p.exists() else '', is_section))

# ============ PDF ============
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='PaperTitle', fontName='Times-Bold', fontSize=16, leading=20, alignment=TA_CENTER, spaceAfter=10, spaceBefore=0))
styles.add(ParagraphStyle(name='PaperAuthor', fontName='Times-Roman', fontSize=11, leading=14, alignment=TA_CENTER, spaceAfter=2))
styles.add(ParagraphStyle(name='PaperAff', fontName='Times-Roman', fontSize=10, leading=12, alignment=TA_CENTER, spaceAfter=12))
styles.add(ParagraphStyle(name='AbsHead', fontName='Times-Bold', fontSize=9, leading=11, alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=2))
styles.add(ParagraphStyle(name='AbsBody', fontName='Times-Roman', fontSize=9, leading=11, alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=6))
styles.add(ParagraphStyle(name='BodyJ', fontName='Times-Roman', fontSize=9, leading=11, alignment=TA_JUSTIFY, spaceBefore=0, spaceAfter=4))
styles.add(ParagraphStyle(name='SecHead', fontName='Times-Roman', fontSize=10, leading=12, alignment=TA_CENTER, spaceBefore=6, spaceAfter=3, textTransform='uppercase'))
styles.add(ParagraphStyle(name='SubHead', fontName='Times-Bold', fontSize=9.5, leading=11, alignment=TA_LEFT, spaceBefore=4, spaceAfter=2))
styles.add(ParagraphStyle(name='SubSub', fontName='Times-Italic', fontSize=9, leading=11, alignment=TA_LEFT, spaceBefore=2, spaceAfter=1))
styles.add(ParagraphStyle(name='Eq', fontName='Times-Roman', fontSize=9, leading=12, alignment=TA_CENTER, spaceBefore=3, spaceAfter=3))
styles.add(ParagraphStyle(name='Cap', fontName='Times-Roman', fontSize=8, leading=10, alignment=TA_CENTER, spaceBefore=2, spaceAfter=6))
styles.add(ParagraphStyle(name='Small', fontName='Times-Roman', fontSize=8, leading=9.5, alignment=TA_LEFT, spaceBefore=0, spaceAfter=2))

# We'll build a simple 2-column PDF using BaseDocTemplate
frameW = (letter[0] - 1.5*inch - 0.24*inch) / 2
frameH = letter[1] - 1.5*inch
leftFrame = Frame(0.75*inch, 0.75*inch, frameW, frameH, id='left', showBoundary=0)
rightFrame = Frame(0.75*inch + frameW + 0.24*inch, 0.75*inch, frameW, frameH, id='right', showBoundary=0)
fullFrame = Frame(0.75*inch, 0.75*inch, letter[0]-1.5*inch, frameH, id='full', showBoundary=0)

def make_doc():
    doc = BaseDocTemplate(str(pdf_out), pagesize=letter, leftMargin=0.75*inch, rightMargin=0.75*inch, topMargin=0.75*inch, bottomMargin=0.75*inch)
    doc.addPageTemplates([
        PageTemplate(id='First', frames=[fullFrame], onPage=lambda c,d: c.setFont('Times-Roman',8)),
        PageTemplate(id='TwoCol', frames=[leftFrame, rightFrame], onPage=lambda c,d: (c.setFont('Times-Roman',8), c.drawCentredString(letter[0]/2, 0.45*inch, str(d.page)))),
    ])
    return doc

story = []
story.append(Paragraph('Energy-Efficient LLM Serving: Gap-Filling Design with Quality-Constrained Routing and Memory-Locality Scheduling', styles['PaperTitle']))
story.append(Paragraph('Shwet Anand', styles['PaperAuthor']))
story.append(Paragraph('Lovely Professional University (LPU)', styles['PaperAff']))
story.append(Paragraph('<b>Abstract</b>—' + clean_inline(section_texts[0][1]), styles['AbsBody']))
story.append(Paragraph('<i>Index Terms—</i>LLM serving, energy efficiency, routing, memory locality, KV cache, quality constraint, scheduling, inference systems.', styles['AbsBody']))
story.append(NextPageTemplate('TwoCol'))
story.append(FrameBreak())

# helper to render tex section content
def render_section_to_story(tex, story):
    # remove section command already in title
    tex = re.sub(r'\\section\{[^}]*\}', '', tex)
    # handle subsections
    lines = tex.split('\n')
    i=0
    in_itemize=False
    in_enumerate=False
    items=[]
    in_table=False
    table_lines=[]
    in_algo=False
    algo_lines=[]
    in_equation=False
    eq_lines=[]
    in_figure=False
    fig_lines=[]
    def flush_list():
        nonlocal items,in_itemize,in_enumerate
        if items:
            for it in items:
                bullet = '- ' if in_itemize else f'{items.index(it)+1}. '
                story.append(Paragraph(bullet + clean_inline(it), styles['BodyJ']))
        items=[]; in_itemize=False; in_enumerate=False
    while i < len(lines):
        line = lines[i].strip()
        if not line:
            i+=1; continue
        if line.startswith('%'):
            i+=1; continue
        if '\\begin{figure' in line:
            in_figure=True; fig_lines=[line]; i+=1; continue
        if in_figure:
            fig_lines.append(line)
            if '\\end{figure' in line:
                in_figure=False
                block='\n'.join(fig_lines)
                # includegraphics
                m=re.search(r'\\includegraphics[^\{]*\{([^}]+)\}', block)
                capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
                cap=clean_inline(capm.group(1)) if capm else 'Figure'
                if m:
                    img_name = Path(m.group(1)).name
                    img_path = fig_dir/img_name
                    if img_path.exists():
                        try:
                            from reportlab.lib.utils import ImageReader
                            iw, ih = ImageReader(str(img_path)).getSize()
                            aspect = ih / float(iw)
                            draw_w = frameW
                            draw_h = draw_w * aspect
                            max_h = 2.2*inch
                            if draw_h > max_h:
                                draw_h = max_h
                                draw_w = draw_h / aspect
                            img = Image(str(img_path), width=draw_w, height=draw_h)
                            img.hAlign = 'CENTER'
                            story.append(KeepTogether([img, Spacer(1,2), Paragraph(f'<i>{cap}</i>', styles['Cap'])]))
                        except Exception:
                            story.append(Paragraph(f'[Figure: {img_name}]', styles['Cap']))
                            story.append(Paragraph(f'<i>{cap}</i>', styles['Cap']))
                    else:
                        story.append(Paragraph(f'<i>{cap}</i>', styles['Cap']))
                else:
                    story.append(Paragraph(f'<i>{cap}</i>', styles['Cap']))
            i+=1; continue
        if '\\begin{table' in line:
            in_table=True; table_lines=[line]; i+=1; continue
        if in_table:
            table_lines.append(line)
            if '\\end{table' in line:
                in_table=False
                block='\n'.join(table_lines)
                capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
                cap=clean_inline(capm.group(1)) if capm else 'Table'
                # parse tabular
                rows=[]
                for tl in block.split('\n'):
                    tl=tl.strip()
                    if tl.startswith('\\') or tl.startswith('%') or not tl: continue
                    if '&' in tl:
                        row=[clean_inline(c.strip().replace('\\','')) for c in tl.replace('\\hline','').replace('\\toprule','').replace('\\midrule','').replace('\\bottomrule','').split('&')]
                        if any(c for c in row): rows.append(row)
                story.append(Paragraph(f'<i>{cap}</i>', styles['Cap']))
                if rows:
                    # normalize
                    maxc=max(len(r) for r in rows)
                    for r in rows:
                        while len(r)<maxc: r.append('')
                    # wrap cell content as Paragraphs so they don't overflow
                    wrapped=[]
                    for ri, row in enumerate(rows):
                        wrow=[]
                        for ci, cell in enumerate(row):
                            sty = ParagraphStyle('Tc'+str(ri)+str(ci), parent=styles['Small'], fontSize=6.2, leading=7.4, fontName=('Times-Bold' if ri==0 else 'Times-Roman'))
                            wrow.append(Paragraph(clean_inline(cell), sty))
                        wrapped.append(wrow)
                    col_w = frameW / maxc
                    t=Table(wrapped, colWidths=[col_w]*maxc, repeatRows=1)
                    t.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Times-Roman'),('FONTSIZE',(0,0),(-1,-1),6.2),('FONTNAME',(0,0),(-1,0),'Times-Bold'),('LINEABOVE',(0,0),(-1,0),0.5,colors.black),('LINEBELOW',(0,0),(-1,0),0.5,colors.black),('LINEBELOW',(0,-1),(-1,-1),0.5,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(1,1),(-1,-1),[colors.white, colors.HexColor('#f7f7f7')]),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#f0f0f0')),('LEFTPADDING',(0,0),(-1,-1),2),('RIGHTPADDING',(0,0),(-1,-1),2),('TOPPADDING',(0,0),(-1,-1),1.5),('BOTTOMPADDING',(0,0),(-1,-1),1.5)]))
                    story.append(KeepTogether([t, Spacer(1,4)]))
                    story.append(Spacer(1,4))
            i+=1; continue
        if '\\begin{algorithm' in line:
            in_algo=True; algo_lines=[line]; i+=1; continue
        if in_algo:
            algo_lines.append(line)
            if '\\end{algorithm' in line:
                in_algo=False
                block='\n'.join(algo_lines)
                capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
                cap=clean_inline(capm.group(1)) if capm else 'Algorithm'
                story.append(Paragraph(f'<b>{cap}</b>', styles['BodyJ']))
                for al in block.split('\n'):
                    al=al.strip()
                    if not al or al.startswith('\\begin') or al.startswith('\\end') or al.startswith('\\label') or al.startswith('\\caption'): continue
                    al=al.replace('\\Require', 'Require:').replace('\\Ensure','Ensure:').replace('\\State','').replace('\\If','If ').replace('\\EndIf','EndIf').replace('\\For','For ').replace('\\EndFor','EndFor').replace('\\Return','Return ')
                    al=clean_inline(al)
                    if al: story.append(Paragraph(al, styles['Small']))
                story.append(Spacer(1,4))
            i+=1; continue
        if '\\begin{equation' in line or '\\begin{aligned' in line or line.startswith('\\['):
            in_equation=True; eq_lines=[line]; i+=1; continue
        if in_equation:
            eq_lines.append(line)
            if '\\end{equation' in line or '\\end{aligned' in line or line.endswith('\\]'):
                in_equation=False
                eq=' '.join(eq_lines)
                eq=clean_inline(eq)
                story.append(Paragraph(eq, styles['Eq']))
            i+=1; continue
        if line.startswith('\\begin{itemize}'):
            flush_list(); in_itemize=True; i+=1; continue
        if line.startswith('\\begin{enumerate}'):
            flush_list(); in_enumerate=True; i+=1; continue
        if line.startswith('\\end{itemize}') or line.startswith('\\end{enumerate}'):
            flush_list(); i+=1; continue
        if line.startswith('\\item'):
            item_text=line[5:].strip()
            # collect continuation
            j=i+1
            while j < len(lines):
                nxt=lines[j].strip()
                if not nxt or nxt.startswith('\\item') or nxt.startswith('\\end{') or nxt.startswith('\\begin{') or nxt.startswith('\\sub') or nxt.startswith('\\section') or nxt.startswith('\\textbf{') or nxt.startswith('\\paragraph'):
                    break
                item_text += ' ' + nxt; j+=1
            items.append(item_text); i=j; continue
        if line.startswith('\\subsection{'):
            flush_list(); m=re.search(r'\\subsection\{([^}]+)\}', line); 
            if m: story.append(Paragraph(clean_inline(m.group(1)), styles['SubHead']))
            i+=1; continue
        if line.startswith('\\subsubsection{'):
            flush_list(); m=re.search(r'\\subsubsection\{([^}]+)\}', line); 
            if m: story.append(Paragraph(clean_inline(m.group(1)), styles['SubSub']))
            i+=1; continue
        if line.startswith('\\paragraph{'):
            flush_list(); m=re.search(r'\\paragraph\{([^}]+)\}', line); rest=line.split('}',1)[1].strip() if '}' in line else ''
            text = (m.group(1)+('. ' + rest if rest else '')) if m else rest
            story.append(Paragraph('<b>'+clean_inline(text)+'</b>', styles['BodyJ']))
            i+=1; continue
        if line.startswith('\\textbf{') and line.endswith('}'):
            flush_list(); story.append(Paragraph(clean_inline(line), styles['SubSub'])); i+=1; continue
        if line.startswith('\\begin{') or line.startswith('\\end{'):
            i+=1; continue
        # normal paragraph - collect
        para=line
        j=i+1
        while j < len(lines):
            nxt=lines[j].strip()
            if not nxt: break
            if nxt.startswith('\\') or nxt.startswith('%'): break
            para += ' ' + nxt; j+=1
        flush_list()
        story.append(Paragraph(clean_inline(para), styles['BodyJ']))
        i=j

for title, tex, is_section in section_texts[1:]:
    story.append(Paragraph(title, styles['SecHead']))
    render_section_to_story(tex, story)

# References (simple)
story.append(Paragraph('References', styles['SecHead']))
refs = [
    '[1] R. Landauer, "Irreversibility and Heat Generation in the Computing Process," IBM J. Res. Dev., 1961.',
    '[2] J. L. Hennessy and D. A. Patterson, Computer Architecture: A Quantitative Approach, 6th ed., Morgan Kaufmann, 2017.',
    '[3] S. Rivoire et al., "JouleSort: A Balanced Energy-Efficiency Benchmark," SIGMOD, 2007.',
    '[4] D. Smirnova et al., "Cost-Aware Model Orchestration for LLM-based Systems," arXiv:2512.01099v2, 2025/2026.',
    '[5] L. Chen, M. Zaharia, J. Zou, "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance," arXiv:2305.05176, 2023.',
    '[6] I. Ong et al., "RouteLLM: Learning to Route LLMs with Preference Data," arXiv:2406.18665, 2024.',
    '[7] W. Kwon et al., "Efficient Memory Management for Large Language Model Serving with PagedAttention," SOSP, 2023.',
    '[8] L. Zheng et al., "SGLang: Efficient Execution of Structured Language Model Programs," arXiv:2312.07104, 2023.',
    '[9] R. Pope et al., "Efficiently Scaling Transformer Inference," MLSys, 2023.',
    '[10] Y. Liu et al., "CacheGen: KV Cache Compression and Streaming for Fast Large Language Model Serving," arXiv:2310.07240, 2023.',
    '[11] Project artifacts: Step 1 math simulation scripts/summaries, Device-A repository, 2026-12-06.',
    '[12] Project artifacts: Big Pickle/Ollama real-inference logs and summaries, Device-A repository, 2026-12-06.',
]
for r in refs:
    story.append(Paragraph(r, styles['Small']))

doc = make_doc()
doc.build(story)
print('pdf ok')
