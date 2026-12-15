import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

root = Path('/Users/shwet/Device-A/research/energy-efficient-ai/paper/final_manuscript')
man = root/'manuscript'
sections_dir = man/'sections'
fig_dir = man/'figures'
docx_out = root/'editable'/'Energy_Efficient_LLM_Serving.docx'

def break_long_tokens(s, n=30):
    return ' '.join([('\u200b'.join([w[k:k+n] for k in range(0,len(w),n)]) if len(w)>n else w) for w in s.split(' ')])

def clean(s):
    s = s.replace('~', ' ').replace('\\%', '%').replace('\\_', '_').replace('\\&', '&').replace('\\#', '#')
    s = re.sub(r'\\textbf\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\emph\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\textit\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\mathrm\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\text\{([^}]*)\}', r'\1', s)
    s = re.sub(r'\\cite\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\ref\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\label\{[^}]*\}', '', s)
    s = s.replace('$', '')
    repl = [('\\mathbb{E}','E'),('\\mathbb{I}','I'),('\\ge','>='),('\\le','<='),('\\approx','~'),
            ('\\times','x'),('\\cdot','*'),('\\mid','|'),('\\in',' in '),('\\to','->'),('\\neq','!='),
            ('\\tau','tau'),('\\pi','pi'),('\\alpha','alpha'),('\\delta','delta'),('\\Delta','Delta'),
            ('\\quad',' '),('\\qquad',' '),('\\,',' '),('\\;',' '),('\\left',''),('\\right',''),
            ('\\min','min'),('\\max','max')]
    for a,b in repl: s=s.replace(a,b)
    s = re.sub(r'\\arg\\min_\{([^}]*)\}', r'argmin_{\1}', s)
    s = re.sub(r'\\arg\\max_\{([^}]*)\}', r'argmax_{\1}', s)
    s = re.sub(r'\\hat\{([^}]*)\}', r'\1_hat', s)
    s = re.sub(r'\\frac\{([^}]*)\}\{([^}]*)\}', r'(\1)/(\2)', s)
    s = re.sub(r'\\[a-zA-Z]+\\*?', '', s)
    s=s.replace('{','').replace('}','')
    s=re.sub(r'\s+',' ',s).strip()
    return break_long_tokens(s)

def set_run_font(run, size=9, bold=False, italic=False, name='Times New Roman'):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic

def add_para(doc, text, style='Normal', size=9, bold=False, italic=False, align=None, space_before=0, space_after=4, indent=None):
    p = doc.add_paragraph(style=style)
    if align: p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if indent: pf.first_line_indent = Inches(indent)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold, italic=italic)
    return p

def add_mixed_para(doc, tex, size=9, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=4, indent=0.2, bold_prefix=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent: pf.first_line_indent = Inches(indent)
    if bold_prefix:
        run = p.add_run(bold_prefix)
        set_run_font(run, size=size, bold=True)
    # handle simple bold/italic markers
    # convert tex to markers
    s = tex.replace('~',' ').replace('\\%','%').replace('\\_','_').replace('\\&','&')
    s = re.sub(r'\\cite\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\ref\{[^}]*\}', '[ref]', s)
    s = re.sub(r'\\label\{[^}]*\}', '', s)
    # split by \textbf and \emph
    tokens = re.split(r'(\\textbf\{[^}]*\}|\\emph\{[^}]*\}|\\textit\{[^}]*\})', s)
    for tok in tokens:
        if not tok: continue
        m = re.match(r'\\textbf\{([^}]*)\}', tok)
        if m:
            run=p.add_run(clean(m.group(1))); set_run_font(run,size=size,bold=True); continue
        m = re.match(r'\\emph\{([^}]*)\}|\\textit\{([^}]*)\}', tok)
        if m:
            run=p.add_run(clean(m.group(1) or m.group(2))); set_run_font(run,size=size,italic=True); continue
        run=p.add_run(clean(tok)); set_run_font(run,size=size)
    return p

def set_two_columns(section):
    sectPr = section._sectPr
    cols = sectPr.xpath('./w:cols')
    if cols:
        cols_el = cols[0]
    else:
        cols_el = OxmlElement('w:cols')
        sectPr.append(cols_el)
    cols_el.set(qn('w:num'), '2')
    cols_el.set(qn('w:space'), '360')  # 0.25 inch in twips
    cols_el.set(qn('w:equalWidth'), '1')

def add_page_number(section):
    # simple footer page number
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_run_font(run, size=9)
    fldChar1 = OxmlElement('w:fldChar'); fldChar1.set(qn('w:fldCharType'), 'begin')
    instrText = OxmlElement('w:instrText'); instrText.set(qn('xml:space'), 'preserve'); instrText.text = 'PAGE'
    fldChar2 = OxmlElement('w:fldChar'); fldChar2.set(qn('w:fldCharType'), 'end')
    run._r.extend([fldChar1, instrText, fldChar2])

doc = Document()
# margins US Letter
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.left_margin = Inches(1.0)
section.right_margin = Inches(1.0)
section.top_margin = Inches(1.0)
section.bottom_margin = Inches(1.0)

# title block (single column)
add_para(doc, 'Energy-Efficient LLM Serving: Gap-Filling Design with Quality-Constrained Routing and Memory-Locality Scheduling', size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
add_para(doc, 'Shwet Anand', size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=1)
add_para(doc, 'Department of Computer Science and Engineering, Lovely Professional University, Punjab, India', size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=1)
add_para(doc, 'Email: shwet3728@gmail.com', size=9.5, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_para(doc, 'Note: This editable DOCX uses a two-column layout for an IEEE-style draft view. Tables/figures are sized to fit within columns; the PDF remains the canonical IEEE-formatted version.', size=9, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# Explicit single-column for title block
section.left_margin = Inches(1.0)
section.right_margin = Inches(1.0)
section.top_margin = Inches(1.0)
section.bottom_margin = Inches(1.0)
sectPr0 = section._sectPr
cols0 = sectPr0.xpath('./w:cols')
cols0_el = cols0[0] if cols0 else OxmlElement('w:cols')
if not cols0:
    sectPr0.append(cols0_el)
cols0_el.set(qn('w:num'), '1')
cols0_el.set(qn('w:space'), '720')
add_page_number(section)

# Two-column layout from Abstract onward (IEEE-like).
body_sec = doc.add_section(WD_SECTION.CONTINUOUS)
body_sec.page_width = Inches(8.5)
body_sec.page_height = Inches(11)
body_sec.left_margin = Inches(1.0)
body_sec.right_margin = Inches(1.0)
body_sec.top_margin = Inches(1.0)
body_sec.bottom_margin = Inches(1.0)
set_two_columns(body_sec)
add_page_number(body_sec)

# abstract
add_para(doc, 'Abstract', style='Heading 1', size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
abstract = (sections_dir/'abstract.tex').read_text().strip()
add_mixed_para(doc, abstract, size=9.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=6, indent=0, bold_prefix=None)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
p.paragraph_format.space_after = Pt(8)
run = p.add_run('Index Terms—')
set_run_font(run, size=9.5, bold=True, italic=False)
run = p.add_run(' LLM serving, energy efficiency, routing, memory locality, KV cache, quality constraint, scheduling, inference systems.')
set_run_font(run, size=9.5, bold=False, italic=False)


section_files = [
    ('I. INTRODUCTION','introduction.tex'),
    ('II. BACKGROUND AND PHYSICAL FOUNDATIONS','background.tex'),
    ('III. RELATED WORK','related_work.tex'),
    ('IV. PROBLEM FORMULATION','problem_formulation.tex'),
    ('V. PROPOSED SYSTEM ARCHITECTURE','architecture.tex'),
    ('VI. MATHEMATICAL MODEL AND ALGORITHMS','mathematical_model.tex'),
    ('VII. IMPLEMENTATION AND EXPERIMENTAL METHODOLOGY','implementation.tex'),
    ('VIII. EXPERIMENTAL RESULTS','results.tex'),
    ('IX. DISCUSSION','discussion.tex'),
    ('X. LIMITATIONS, THREATS TO VALIDITY, AND FUTURE WORK','limitations.tex'),
    ('XI. CONCLUSION','conclusion.tex'),
]

def set_col_widths(table, widths):
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = width

def add_table_from_block(doc, block, total_inches=3.1):
    capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
    cap=clean(capm.group(1)) if capm else 'Table'
    rows=[]
    for tl in block.split('\n'):
        tl=tl.strip()
        if not tl or tl.startswith('\\'): 
            if '&' not in tl: continue
        if '&' in tl:
            row=[clean(c.strip().replace('\\\\','')) for c in tl.replace('\\hline','').replace('\\toprule','').replace('\\midrule','').replace('\\bottomrule','').split('&')]
            row=[c for c in row] # keep empties
            if any(c.strip() for c in row): rows.append(row)
    if not rows:
        add_para(doc, cap, size=8, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
        return
    maxc=max(len(r) for r in rows)
    for r in rows:
        while len(r)<maxc: r.append('')
    add_para(doc, cap, size=9, italic=True, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    t = doc.add_table(rows=len(rows), cols=maxc)
    t.style = 'Table Grid'
    t.autofit = False
    # fit within provided width
    total_twips = int(total_inches * 1440)
    # content-based widths
    weights=[]
    for j in range(maxc):
        w=max((len(rows[i][j]) for i in range(len(rows))), default=4)
        # bias first row a bit
        w=max(w, len(rows[0][j]) if rows else 4)
        weights.append(max(6,min(w,48)))
    s=sum(weights)
    col_twips=[max(720, int(total_twips*(w/s))) for w in weights]
    diff=total_twips-sum(col_twips)
    col_twips[-1]+=diff
    try:
        set_col_widths(t, [int(Inches(6.5)*w/total_twips) for w in col_twips])
    except Exception:
        pass
    try:
        tbl = t._tbl
        tblPr = tbl.tblPr if tbl.tblPr is not None else tbl.add_tblPr()
        from docx.oxml.ns import qn as _qn
        from docx.oxml import OxmlElement as _OxmlElement
        # remove existing tblW
        for existing in tblPr.findall(_qn('w:tblW')):
            tblPr.remove(existing)
        tblW = _OxmlElement('w:tblW'); tblW.set(_qn('w:w'), str(total_twips)); tblW.set(_qn('w:type'), 'dxa'); tblPr.append(tblW)
        # fixed layout
        for existing in tblPr.findall(_qn('w:tblLayout')):
            tblPr.remove(existing)
        tblLayout = _OxmlElement('w:tblLayout'); tblLayout.set(_qn('w:type'), 'fixed'); tblPr.append(tblLayout)
        # margins
        for existing in tblPr.findall(_qn('w:tblCellMar')):
            tblPr.remove(existing)
        tblCellMar = _OxmlElement('w:tblCellMar')
        for side, val in (('top','57'),('left','57'),('bottom','57'),('right','57')):
            el=_OxmlElement(f'w:{side}'); el.set(_qn('w:w'),val); el.set(_qn('w:type'),'dxa'); tblCellMar.append(el)
        tblPr.append(tblCellMar)
        for existing in tblPr.findall(_qn('w:tblInd')):
            tblPr.remove(existing)
        # full borders (outer 8 = 1pt, inner 6 = 0.75pt)
        for existing in tblPr.findall(_qn('w:tblBorders')):
            tblPr.remove(existing)
        borders = _OxmlElement('w:tblBorders')
        for side in ('top','left','bottom','right','insideH','insideV'):
            b=_OxmlElement(f'w:{side}')
            b.set(_qn('w:val'),'single')
            b.set(_qn('w:sz'),'8' if side in ('top','left','bottom','right') else '6')
            b.set(_qn('w:space'),'0')
            b.set(_qn('w:color'),'222222')
            borders.append(b)
        tblPr.append(borders)
        # grid
        tblGrid = tbl.find(_qn('w:tblGrid'))
        if tblGrid is None:
            tblGrid = _OxmlElement('w:tblGrid')
            tbl.insert(0, tblGrid)
        for gc in tblGrid.findall(_qn('w:gridCol')):
            tblGrid.remove(gc)
        for w in col_twips:
            gc = _OxmlElement('w:gridCol'); gc.set(_qn('w:w'), str(w)); tblGrid.append(gc)
        # cell widths/borders/shading
        for ri,row in enumerate(t.rows):
            # repeat header row
            if ri==0:
                trPr = row._tr.trPr if row._tr.trPr is not None else _OxmlElement('w:trPr')
                if row._tr.trPr is None: row._tr.insert(0,trPr)
                for ex in trPr.findall(_qn('w:tblHeader')):
                    trPr.remove(ex)
                hdr=_OxmlElement('w:tblHeader'); hdr.set(_qn('w:val'),'1'); trPr.append(hdr)
            for ci,cell in enumerate(row.cells):
                tcPr = cell._tc.tcPr
                if tcPr is None:
                    tcPr = _OxmlElement('w:tcPr'); cell._tc.insert(0, tcPr)
                for ex in tcPr.findall(_qn('w:tcW')):
                    tcPr.remove(ex)
                tcW = _OxmlElement('w:tcW'); tcW.set(_qn('w:w'), str(col_twips[ci])); tcW.set(_qn('w:type'), 'dxa'); tcPr.append(tcW)
                for ex in tcPr.findall(_qn('w:noWrap')):
                    tcPr.remove(ex)
                noWrap = _OxmlElement('w:noWrap'); noWrap.set(_qn('w:val'),'0'); tcPr.append(noWrap)
                # cell borders (explicit)
                for ex in tcPr.findall(_qn('w:tcBorders')):
                    tcPr.remove(ex)
                tcb=_OxmlElement('w:tcBorders')
                for side in ('top','left','bottom','right'):
                    b=_OxmlElement(f'w:{side}'); b.set(_qn('w:val'),'single'); b.set(_qn('w:sz'),'6'); b.set(_qn('w:space'),'0'); b.set(_qn('w:color'),'222222'); tcb.append(b)
                tcPr.append(tcb)
                # header shading
                if ri==0:
                    for ex in tcPr.findall(_qn('w:shd')):
                        tcPr.remove(ex)
                    shd=_OxmlElement('w:shd'); shd.set(_qn('w:val'),'clear'); shd.set(_qn('w:color'),'auto'); shd.set(_qn('w:fill'),'F2F2F2'); tcPr.append(shd)
                # vertical align
                for ex in tcPr.findall(_qn('w:vAlign')):
                    tcPr.remove(ex)
                va=_OxmlElement('w:vAlign'); va.set(_qn('w:val'),'center'); tcPr.append(va)
    except Exception:
        pass
    def _wrap_long(s, n=14):
        # insert soft breaks for very long tokens and break-friendly chars
        out=[]
        for w in s.split(' '):
            # insert zero-width breaks after common separators
            w2 = (w.replace('_','_\u200b')
                    .replace('/','/\u200b')
                    .replace('+','+\u200b')
                    .replace('-','-\u200b')
                    .replace('.','.\u200b')
                    .replace('=','=\u200b')
                    .replace('(','(\u200b')
                    .replace(')',')\u200b'))
            # also hard-break very long runs without separators
            parts=[]
            cur=''
            for ch in w2:
                cur+=ch
                if ch!='\u200b' and len(cur.replace('\u200b',''))>=n:
                    vis=0; idx=0
                    for k,c in enumerate(cur):
                        if c!='\u200b':
                            vis+=1
                        if vis>=n:
                            idx=k+1; break
                    parts.append(cur[:idx]+'\u200b')
                    cur=cur[idx:]
            parts.append(cur)
            out.append(''.join(parts))
        return ' '.join(out)
    # adaptive font size: shrink when content is dense so text never crosses grid borders
    max_cell = max((len(c.strip()) for row in rows for c in row), default=0)
    total_chars = sum(len(c.strip()) for row in rows for c in row)
    body_size = 8.0
    if maxc >= 6: body_size = 6.8
    elif maxc == 5: body_size = 7.0
    elif maxc == 4: body_size = 7.4
    if max_cell > 45: body_size -= 0.3
    if max_cell > 70: body_size -= 0.4
    if total_chars > 450: body_size -= 0.2
    if total_chars > 800: body_size -= 0.3
    body_size = max(6.0, body_size)
    header_size = min(body_size + 0.2, 8.0)
    wrap_n = 10 if maxc >= 5 else (12 if maxc == 4 else 16)
    for i,row in enumerate(rows):
        for j,cell in enumerate(row):
            t.rows[i].cells[j].text = _wrap_long(cell.strip(), n=wrap_n)
            for para in t.rows[i].cells[j].paragraphs:
                # numeric columns right-align (heuristic)
                is_num = bool(re.fullmatch(r'[0-9,./%+\-]+', rows[i][j].strip()))
                para.alignment = WD_ALIGN_PARAGRAPH.RIGHT if (j>0 and is_num) else WD_ALIGN_PARAGRAPH.LEFT
                para.paragraph_format.space_before = Pt(0.5)
                para.paragraph_format.space_after = Pt(0.5)
                para.paragraph_format.line_spacing = 1.0
                for run in para.runs:
                    set_run_font(run, size=header_size if i==0 else body_size, bold=(i==0))
    doc.add_paragraph() # spacing

def add_figure(doc, block, width_inches=3.1):
    m=re.search(r'\\includegraphics[^\{]*\{([^}]+)\}', block)
    capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
    cap=clean(capm.group(1)) if capm else 'Figure'
    if m:
        img_name = Path(m.group(1)).name
        img_path = fig_dir/img_name
        if img_path.exists():
            try:
                doc.add_picture(str(img_path), width=Inches(width_inches))
                last_paragraph = doc.paragraphs[-1]
                last_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            except Exception:
                add_para(doc, f'[Figure: {img_name}]', size=8, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_para(doc, cap, size=8.5, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=3)

def render_tex(doc, tex):
    tex = re.sub(r'\\section\{[^}]*\}', '', tex)
    lines = tex.split('\n')
    i=0
    in_itemize=False; in_enumerate=False; items=[]
    in_table=False; table_lines=[]
    in_algo=False; algo_lines=[]
    in_equation=False; eq_lines=[]
    in_figure=False; fig_lines=[]
    def flush_list():
        nonlocal items,in_itemize,in_enumerate
        if items:
            for idx,it in enumerate(items,1):
                prefix = ('- ' if in_itemize else f'{idx}. ')
                add_mixed_para(doc, prefix + it, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=1, indent=0.15)
        items=[]; in_itemize=False; in_enumerate=False
    while i < len(lines):
        line = lines[i].rstrip()
        sline=line.strip()
        if not sline: i+=1; continue
        if sline.startswith('%'): i+=1; continue
        if '\\begin{figure' in sline:
            in_figure=True; fig_lines=[sline]; i+=1; continue
        if in_figure:
            fig_lines.append(sline)
            if '\\end{figure' in sline:
                in_figure=False; add_figure(doc, '\n'.join(fig_lines))
            i+=1; continue
        if '\\begin{table' in sline:
            in_table=True; table_lines=[sline]; i+=1; continue
        if in_table:
            table_lines.append(sline)
            if '\\end{table' in sline:
                in_table=False; add_table_from_block(doc, '\n'.join(table_lines))
            i+=1; continue
        if '\\begin{algorithm' in sline:
            in_algo=True; algo_lines=[sline]; i+=1; continue
        if in_algo:
            algo_lines.append(sline)
            if '\\end{algorithm' in sline:
                in_algo=False
                block='\n'.join(algo_lines)
                capm=re.search(r'\\caption\{(.+?)\}', block, re.S)
                cap=clean(capm.group(1)) if capm else 'Algorithm'
                add_para(doc, cap, size=9.5, bold=True, space_after=2)
                for al in block.split('\n'):
                    al=al.strip()
                    if not al or al.startswith('\\begin') or al.startswith('\\end') or al.startswith('\\label') or al.startswith('\\caption'): continue
                    al=al.replace('\\Require','Require:').replace('\\Ensure','Ensure:').replace('\\State','').replace('\\If','If ').replace('\\EndIf','EndIf').replace('\\For','For ').replace('\\EndFor','EndFor').replace('\\Return','Return ')
                    al=clean(al)
                    if al: add_para(doc, al, size=9, space_after=1)
            i+=1; continue
        if '\\begin{equation' in sline or '\\begin{aligned' in sline:
            in_equation=True; eq_lines=[sline]; i+=1; continue
        if in_equation:
            eq_lines.append(sline)
            if '\\end{equation' in sline or '\\end{aligned' in sline:
                in_equation=False
                eq=' '.join(eq_lines)
                eq=clean(eq)
                add_para(doc, eq, size=10, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=3)
            i+=1; continue
        if sline.startswith('\\begin{itemize}'): flush_list(); in_itemize=True; i+=1; continue
        if sline.startswith('\\begin{enumerate}'): flush_list(); in_enumerate=True; i+=1; continue
        if sline.startswith('\\end{itemize}') or sline.startswith('\\end{enumerate}'): flush_list(); i+=1; continue
        if sline.startswith('\\item'):
            item_text=sline[5:].strip()
            j=i+1
            while j < len(lines):
                nxt=lines[j].strip()
                if not nxt or nxt.startswith('\\item') or nxt.startswith('\\end{') or nxt.startswith('\\begin{') or nxt.startswith('\\sub') or nxt.startswith('\\section'): break
                item_text += ' ' + nxt; j+=1
            items.append(item_text); i=j; continue
        if sline.startswith('\\subsection{'):
            flush_list(); m=re.search(r'\\subsection\{([^}]+)\}', sline)
            if m: add_para(doc, clean(m.group(1)), style='Heading 2', size=10, bold=True, space_before=4, space_after=2)
            i+=1; continue
        if sline.startswith('\\subsubsection{'):
            flush_list(); m=re.search(r'\\subsubsection\{([^}]+)\}', sline)
            if m: add_para(doc, clean(m.group(1)), style='Heading 3', size=9.5, bold=True, italic=False, space_before=2, space_after=1)
            i+=1; continue
        if sline.startswith('\\begin{') or sline.startswith('\\end{'):
            i+=1; continue
        # paragraph
        para=sline
        j=i+1
        while j < len(lines):
            nxt=lines[j].strip()
            if not nxt: break
            if nxt.startswith('\\') or nxt.startswith('%'): break
            para += ' ' + nxt; j+=1
        flush_list()
        add_mixed_para(doc, para, size=10.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=4, indent=0.2)
        i=j

for title, fn in section_files:
    add_para(doc, title, style='Heading 1', size=12, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=3)
    render_tex(doc, (sections_dir/fn).read_text())

add_para(doc, 'References', style='Heading 1', size=12, bold=True, space_before=8, space_after=4)
refs = [
    '[1] R. Landauer, "Irreversibility and Heat Generation in the Computing Process," IBM J. Res. Dev., vol. 5, no. 3, pp. 183-191, 1961.',
    '[2] J. L. Hennessy and D. A. Patterson, Computer Architecture: A Quantitative Approach, 6th ed. Morgan Kaufmann, 2017.',
    '[3] S. Rivoire, M. A. Shah, P. Ranganathan, and C. Kozyrakis, "JouleSort: A Balanced Energy-Efficiency Benchmark," in Proc. ACM SIGMOD, 2007, pp. 365-376.',
    '[4] D. Smirnova, H. Nasiri, M. Adamska, Z. Yu, and P. Garraghan, "Cost-Aware Model Orchestration for LLM-based Systems," arXiv:2512.01099v2, 2025. [Local PDF verified]',
    '[5] L. Chen, M. Zaharia, and J. Zou, "FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance," arXiv:2305.05176, 2023.',
    '[6] I. Ong et al., "RouteLLM: Learning to Route LLMs with Preference Data," arXiv:2406.18665, 2024.',
    '[7] W. Kwon et al., "Efficient Memory Management for Large Language Model Serving with PagedAttention," in Proc. SOSP, 2023.',
    '[8] L. Zheng et al., "SGLang: Efficient Execution of Structured Language Model Programs," arXiv:2312.07104, 2023.',
    '[9] R. Pope et al., "Efficiently Scaling Transformer Inference," in Proc. MLSys, 2023.',
    '[10] Y. Liu et al., "CacheGen: KV Cache Compression and Streaming for Fast Large Language Model Serving," arXiv:2310.07240, 2023.',
    '[11] Project artifacts (Device-A, 2026-12-06): Step 1 J-ROUTE/MDB-Sched simulation scripts and JSON summaries in results/step1/.',
    '[12] Project artifacts (Device-A, 2026-12-06): Ollama/Big Pickle real-inference logs and summaries in results/step2/.',
]
for r in refs:
    add_para(doc, r, size=9.5, space_after=2)

doc.save(str(docx_out))
print('docx ok')
