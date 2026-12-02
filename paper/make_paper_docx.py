import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._element.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._element.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_research_paper_docx():
    doc = Document()

    # Set page margins (1 inch all sides)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Style defaults
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(6)

    with open('paper/paper_current.md', encoding='utf-8') as f:
        raw_text = f.read()

    lines = [l.strip() for l in raw_text.splitlines()]

    # Title & Metadata
    title = lines[0]
    author_info = lines[1]

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(8)
    p_title.paragraph_format.space_before = Pt(0)
    run_title = p_title.add_run(title)
    run_title.font.name = 'Times New Roman'
    run_title.font.size = Pt(18)
    run_title.font.bold = True
    run_title.font.color.rgb = RGBColor(0x0a, 0x19, 0x31)

    p_author = doc.add_paragraph()
    p_author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_author.paragraph_format.space_after = Pt(18)
    run_author = p_author.add_run(author_info)
    run_author.font.name = 'Times New Roman'
    run_author.font.size = Pt(10.5)
    run_author.font.italic = True
    run_author.font.color.rgb = RGBColor(0x44, 0x44, 0x44)

    # Process remaining lines
    i = 2
    in_abstract = False
    in_table = False
    table_lines = []

    def flush_table(lines_to_flush):
        if not lines_to_flush:
            return
        rows_data = [l.split('\t') for l in lines_to_flush]
        col_count = max(len(r) for r in rows_data)
        table = doc.add_table(rows=len(rows_data), cols=col_count)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        for r_idx, row in enumerate(rows_data):
            for c_idx, val in enumerate(row):
                cell = table.cell(r_idx, c_idx)
                cell.text = val.strip()
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                set_cell_margins(cell, top=120, bottom=120, left=160, right=160)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
                for run in p.runs:
                    run.font.name = 'Times New Roman'
                    if r_idx == 0:
                        run.font.bold = True
                        run.font.size = Pt(10)
                        set_cell_background(cell, "EAEAEA")
                    else:
                        run.font.size = Pt(9.5)
                        if r_idx % 2 == 1:
                            set_cell_background(cell, "F9F9F9")
        doc.add_paragraph().paragraph_format.space_after = Pt(6)

    while i < len(lines):
        line = lines[i]

        if not line:
            if in_table:
                flush_table(table_lines)
                table_lines = []
                in_table = False
            i += 1
            continue

        # Check for table line
        if '\t' in line:
            in_table = True
            table_lines.append(line)
            i += 1
            continue
        elif in_table:
            flush_table(table_lines)
            table_lines = []
            in_table = False

        # Abstract section header
        if line.lower() == 'abstract':
            in_abstract = True
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run("Abstract")
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.font.bold = True
            i += 1
            continue

        # Keywords
        if line.startswith("Keywords:"):
            in_abstract = False
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(14)
            run_lbl = p.add_run("Keywords: ")
            run_lbl.font.name = 'Times New Roman'
            run_lbl.font.size = Pt(10)
            run_lbl.font.bold = True
            run_val = p.add_run(line[len("Keywords:"):].strip())
            run_val.font.name = 'Times New Roman'
            run_val.font.size = Pt(10)
            run_val.font.italic = True
            i += 1
            continue

        # Section Headings (e.g., "1. Introduction", "2. Background and Related Work", etc.)
        is_h1 = False
        is_h2 = False
        is_h3 = False

        clean_line = line.lstrip('#').strip()

        if clean_line.startswith(('1. ', '2. ', '3. ', '4. ', '5. ', '6. ', '7. ', '8. ', 'References')):
            is_h1 = True
        elif clean_line.startswith(('3.1', '3.2', '3.3', '3.4', '3.5', '3.6', '3.7',
                                   '4.1', '4.2', '4.3',
                                   '5.1', '5.2', '5.3', '5.4', '5.5', '5.6',
                                   '6.1', '6.2', '6.3', '6.4')):
            is_h2 = True
        elif line.startswith('### '):
            is_h2 = True
        elif line.startswith('#### '):
            is_h3 = True

        if is_h1:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(13.5)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x0a, 0x19, 0x31)
            i += 1
            continue

        if is_h2:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(12)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x1a, 0x2e, 0x4d)
            i += 1
            continue

        if is_h3:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(clean_line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.italic = True
            i += 1
            continue

        # Bullet point or numbered item
        if line.startswith(('•', '-', '* ')) or (len(line) > 2 and line[0].isdigit() and line[1] in ('.', ')')):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.left_indent = Inches(0.3)
            run = p.add_run(line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10.5)
            i += 1
            continue

        # Normal prose paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        if in_abstract:
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.right_indent = Inches(0.25)
            run = p.add_run(line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(10)
        else:
            run = p.add_run(line)
            run.font.name = 'Times New Roman'
            run.font.size = Pt(11)
        i += 1

    if in_table:
        flush_table(table_lines)

    output_path = 'paper/AI_Career_Copilot_Research_Paper.docx'
    doc.save(output_path)
    print(f"Successfully generated {output_path}")

if __name__ == '__main__':
    create_research_paper_docx()
