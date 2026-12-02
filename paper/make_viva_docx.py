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

def create_viva_guide_docx():
    doc = Document()

    # Set page margins (1 inch)
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Base style
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = RGBColor(0x22, 0x22, 0x22)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4)

    with open('paper/VIVA_PREPARATION_GUIDE.md', encoding='utf-8') as f:
        raw_text = f.read()

    lines = raw_text.splitlines()

    i = 0
    in_code_block = False
    code_lines = []
    in_table = False
    table_lines = []

    def flush_table(lines_to_flush):
        if not lines_to_flush:
            return
        # Parse markdown table
        rows_data = []
        for l in lines_to_flush:
            parts = [p.strip() for p in l.split('|')[1:-1]]
            if all(set(p) <= set('-: ') for p in parts):
                continue # separator
            rows_data.append(parts)

        if not rows_data:
            return

        col_count = max(len(r) for r in rows_data)
        table = doc.add_table(rows=len(rows_data), cols=col_count)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = True

        for r_idx, row in enumerate(rows_data):
            for c_idx in range(col_count):
                cell = table.cell(r_idx, c_idx)
                val = row[c_idx] if c_idx < len(row) else ""
                cell.text = val
                cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                set_cell_margins(cell, top=100, bottom=100, left=140, right=140)
                p = cell.paragraphs[0]
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
                for run in p.runs:
                    run.font.name = 'Calibri'
                    if r_idx == 0:
                        run.font.bold = True
                        run.font.size = Pt(10)
                        set_cell_background(cell, "0A1931")
                        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    else:
                        run.font.size = Pt(9.5)
                        if r_idx % 2 == 1:
                            set_cell_background(cell, "F4F6F9")
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    def flush_code(lines_to_flush):
        if not lines_to_flush:
            return
        table = doc.add_table(rows=1, cols=1)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        cell = table.cell(0, 0)
        set_cell_background(cell, "F0F3F6")
        set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run('\n'.join(lines_to_flush))
        run.font.name = 'Consolas'
        run.font.size = Pt(9.5)
        run.font.color.rgb = RGBColor(0x1a, 0x2e, 0x4d)
        doc.add_paragraph().paragraph_format.space_after = Pt(4)

    while i < len(lines):
        line = lines[i]
        trimmed = line.strip()

        # Handle code blocks
        if trimmed.startswith('```'):
            if in_code_block:
                flush_code(code_lines)
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # Handle tables
        if trimmed.startswith('|') and trimmed.endswith('|'):
            in_table = True
            table_lines.append(trimmed)
            i += 1
            continue
        elif in_table:
            flush_table(table_lines)
            table_lines = []
            in_table = False

        if not trimmed:
            i += 1
            continue

        # Document Header
        if trimmed.startswith('# AI CAREER COPILOT'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run("AI CAREER COPILOT — VIVA VOCE & DEFENSE GUIDE")
            run.font.name = 'Calibri'
            run.font.size = Pt(20)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x0a, 0x19, 0x31)
            i += 1
            continue

        if trimmed.startswith('**Project Title:**') or trimmed.startswith('**Author:**') or trimmed.startswith('**Technology'):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(trimmed.replace('**', ''))
            run.font.name = 'Calibri'
            run.font.size = Pt(10)
            run.font.italic = True
            run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)
            i += 1
            continue

        if trimmed == '---':
            i += 1
            continue

        # Headings
        if trimmed.startswith('## '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(trimmed[3:])
            run.font.name = 'Calibri'
            run.font.size = Pt(14)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x0a, 0x19, 0x31)
            i += 1
            continue

        if trimmed.startswith('### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(trimmed[4:])
            run.font.name = 'Calibri'
            run.font.size = Pt(12)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x1a, 0x2e, 0x4d)
            i += 1
            continue

        if trimmed.startswith('#### '):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(trimmed[5:])
            run.font.name = 'Calibri'
            run.font.size = Pt(11)
            run.font.bold = True
            run.font.color.rgb = RGBColor(0x2d, 0x4a, 0x77)
            i += 1
            continue

        # Model Answer Callout
        if trimmed.startswith('**Model Answer:**') or trimmed.startswith('*"'):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(trimmed.replace('**', ''))
            run.font.name = 'Calibri'
            run.font.size = Pt(10.5)
            run.font.italic = True
            run.font.color.rgb = RGBColor(0x1a, 0x3a, 0x5a)
            i += 1
            continue

        # Bullet points
        if trimmed.startswith(('-', '•', '* ')) or (len(trimmed) > 2 and trimmed[0].isdigit() and trimmed[1] in ('.', ')')):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            # bold stripping
            run = p.add_run(trimmed.replace('**', ''))
            run.font.name = 'Calibri'
            run.font.size = Pt(10.5)
            i += 1
            continue

        # Normal paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(trimmed.replace('**', ''))
        run.font.name = 'Calibri'
        run.font.size = Pt(11)
        i += 1

    if in_table:
        flush_table(table_lines)
    if in_code_block:
        flush_code(code_lines)

    output_path = 'paper/VIVA_PREPARATION_GUIDE.docx'
    doc.save(output_path)
    print(f"Successfully generated {output_path}")

if __name__ == '__main__':
    create_viva_guide_docx()
