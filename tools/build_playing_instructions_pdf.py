"""Print the three article methods, stopping before their explanations.

Usage: python tools/build_playing_instructions_pdf.py
Requires reportlab and locally installed Aptos fonts (see paper/README.md).
Wording comes from the method documents; only Markdown
markup, soft wrapping and typographic dashes are converted.
"""
from pathlib import Path
import argparse
import os
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, PageBreak, Spacer, Table,
    TableStyle, CondPageBreak, KeepTogether,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'output/pdf/three-methods-playing-instructions.pdf'
METHODS = (
    ('krk-half-board-method.md', 'KRK half-board', '## Explanations'),
    ('krk-quarter-board-method.md', 'KRK quarter-board', '## Explanations'),
    ('kqk-knight-follow-method.md', 'KQK Knight Follow', '## Explanations'),
)
BODY = ParagraphStyle('body', fontName='Aptos', fontSize=10.7,
                      bulletFontName='Aptos', bulletFontSize=10.7,
                      leading=12.8, spaceAfter=5, allowWidows=0, allowOrphans=0)
HEAD = {
    1: ParagraphStyle('title', fontName='AptosDisplay-Bold', fontSize=19,
                      leading=23, spaceAfter=14, keepWithNext=True),
    2: ParagraphStyle('section', fontName='AptosDisplay-Bold', fontSize=13,
                      leading=16, spaceBefore=10, spaceAfter=7, keepWithNext=True),
    3: ParagraphStyle('subsection', fontName='AptosDisplay-Bold', fontSize=11.4,
                      leading=14, spaceBefore=8, spaceAfter=6, keepWithNext=True),
    4: ParagraphStyle('phase', fontName='AptosDisplay-Bold', fontSize=11.4,
                      leading=14, spaceBefore=9, spaceAfter=6, keepWithNext=True),
    5: ParagraphStyle('direction', fontName='AptosDisplay-Bold', fontSize=11,
                      leading=14, spaceBefore=8, spaceAfter=6, keepWithNext=True),
}


def register_fonts(directory):
    """Find installed faces by font metadata, not Office's numeric filenames."""
    required = {'Aptos', 'Aptos-Bold', 'Aptos-Italic', 'Aptos-BoldItalic',
                'AptosDisplay-Bold'}
    found = set()
    paths = list(directory.glob('*.ttf'))
    for family in ('Aptos', 'Aptos Display'):
        paths.extend((directory / family).glob('*.ttf'))
    for path in sorted(paths):
        font = TTFont(path.stem, str(path))
        name = font.face.name.decode('utf-8')
        if name in required and name not in found:
            font.fontName = name
            pdfmetrics.registerFont(font)
            found.add(name)
    missing = required - found
    if missing:
        raise ValueError('Missing Aptos fonts: ' + ', '.join(sorted(missing)) +
                         '. Supply --font-dir containing the installed TTF files.')
    pdfmetrics.registerFontFamily('Aptos', normal='Aptos', bold='Aptos-Bold',
                                  italic='Aptos-Italic', boldItalic='Aptos-BoldItalic')


def markup(text):
    text = escape(text.replace('\u2013', '-').replace('\u2014', '-'))
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)


class PrintDocument(BaseDocTemplate):
    method = ''

    def afterFlowable(self, flowable):
        if getattr(flowable, 'method_title', None):
            self.method = flowable.method_title
            self.canv.bookmarkPage(self.method)
            self.canv.addOutlineEntry(self.method, self.method)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor('#b0b0b0'))
    canvas.line(45, 39, A4[0] - 45, 39)
    canvas.setFont('Aptos', 8)
    canvas.drawString(45, 26, 'Development draft | Practical usability untested')
    canvas.drawRightString(A4[0] - 45, 26, str(doc.page))
    canvas.restoreState()


def flowables(source, title):
    """Small Markdown subset used in the three methods, including nested lists."""
    lines = source.splitlines()
    out, paragraph, rows = [], [], []
    indent = 0
    bullet = None

    def flush():
        nonlocal paragraph, bullet
        if not paragraph:
            return
        text = ' '.join(paragraph)
        style = ParagraphStyle('paragraph', parent=BODY,
                               leftIndent=indent, bulletIndent=max(0, indent - 12))
        if text.startswith(('**Enter if:**', '**For a ', '**Otherwise')) or text.endswith(':'):
            style.keepWithNext = True
        if text.startswith('**Exit state:**'):
            style.keepWithNext = True
        out.append(Paragraph(markup(text), style, bulletText=bullet))
        paragraph, bullet = [], None

    def flush_table():
        if not rows:
            return
        cells = [[c.strip() for c in r.strip('|').split('|')] for r in rows]
        cells.pop(1)
        data = [[Paragraph(markup(c), ParagraphStyle('cell', parent=BODY,
                  fontSize=9.5, leading=12, spaceAfter=0)) for c in row] for row in cells]
        table = Table(data, colWidths=[110, 104, 124, 104], repeatRows=1, hAlign='LEFT')
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#eeeeee')),
            ('LINEBELOW', (0, 0), (-1, 0), .6, colors.grey),
            ('LINEBELOW', (0, -1), (-1, -1), .6, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        out.extend([table, Spacer(1, 7)])
        rows.clear()

    for line in lines:
        if rows and not line.startswith('|'):
            flush_table()
        if not line.strip():
            flush()
            continue
        heading = re.match(r'^(#{1,5}) (.+)$', line)
        if heading:
            flush()
            level = len(heading[1])
            heading_text = title if level == 1 else heading[2]
            if heading_text == 'Playing instructions':
                out.append(CondPageBreak(300))
            if 'Phase ' in heading_text or heading_text in ('Rank Instructions', 'File Instructions'):
                out.append(CondPageBreak(225))
            p = Paragraph(markup(heading_text), HEAD[level])
            p.section_name, p.section_level = heading_text, level
            if level == 1:
                p.method_title = title
            out.append(p)
            continue
        if line.startswith('|'):
            flush()
            rows.append(line)
            continue
        item = re.match(r'^(\s*)(-|\d+\.) (.+)$', line)
        if item and item[3].startswith('Then ') and paragraph:
            paragraph.append('- ' + item[3])
            continue
        if item:
            flush()
            indent = 12 + 11 * (len(item[1]) // 2)
            bullet = '\u2022' if item[2] == '-' else item[2]
            paragraph = [item[3]]
        else:
            if not paragraph:
                indent = 11 * (len(line) - len(line.lstrip())) // 2
            paragraph.append(line.strip())
    flush()
    flush_table()
    grouped = []
    index = 0
    keep = {'King approach', 'Finishing squares', 'Finishing squares and cages',
            'Phase zero: stalemate prevention', 'Corner mating task'}
    while index < len(out):
        element = out[index]
        if isinstance(element, Paragraph) and element.getPlainText().startswith('3.3 King waiting move.'):
            end = index + 1
            while end < len(out) and not (isinstance(out[end], Paragraph)
                    and out[end].getPlainText().startswith('3.4 Approach.')):
                end += 1
            grouped.append(KeepTogether(out[index:end]))
            index = end
        elif getattr(element, 'section_name', '') in keep:
            end = index + 1
            while end < len(out) and getattr(out[end], 'section_level', 9) > element.section_level:
                end += 1
            grouped.append(KeepTogether(out[index:end]))
            index = end
        else:
            grouped.append(element)
            index += 1
    return grouped


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    local = Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData/Local'))
    parser.add_argument('--font-dir', type=Path,
                        default=local / 'Microsoft/FontCache/4/CloudFonts',
                        help='Directory with Aptos TTF files, or its Aptos and Aptos Display subdirectories')
    args = parser.parse_args()
    register_fonts(args.font_dir)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = PrintDocument(str(OUTPUT), pagesize=A4, leftMargin=45, rightMargin=45,
                        topMargin=40, bottomMargin=53, title='Three methods: playing instructions',
                        author='Daniel', pageCompression=1)
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height,
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates(PageTemplate('instructions', frames=[frame], onPage=footer))
    story = []
    for index, (filename, title, end) in enumerate(METHODS):
        text = (ROOT / 'docs/methods' / filename).read_text(encoding='utf-8')
        assert text.count(end) == 1
        if index:
            story.append(PageBreak())
        story.extend(flowables(text.split(end)[0], title))
    doc.build(story)
    print(OUTPUT)


if __name__ == '__main__':
    main()
