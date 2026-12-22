"""Build the research papers. Run from the repository root with reportlab 4, fonttools and brotli.

    python evals/paper.py                 the leak paper, output/pdf/ALMA-paper.pdf
    python evals/paper.py groundwater     the groundwater working paper, output/pdf/ALMA-groundwater.pdf

Every number is read from results/ or recomputed here. The build is repeatable byte for byte."""
from io import BytesIO
from math import comb
from pathlib import Path
import json
import re
import sys
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, FrameBreak, KeepTogether, NextPageTemplate,
                                PageTemplate, Paragraph, Spacer, Table, TableStyle)

from mark import mark

INK, GRAY, BLUE, PALE, RULE = '#171818', '#5d6064', '#2E3AE8', '#aeb3c0', '#d5d8df'
W, H = A4
EDGE, GAP = 45, 19
COL = (W - 2 * EDGE - GAP) / 2
read = lambda path: json.loads(Path(path).read_text())
PAPERS = {
    'leak': dict(text='evals/paper_text.py', sources='evals/references.json', pdf='output/pdf/ALMA-paper.pdf', top=322,
                 short='Let each pipe be its own control', subject='Acoustic leak detection in buried irrigation lines',
                 status='Preprint, December 2026 · Not peer reviewed', first='Research paper · Preprint, December 2026 · Not peer reviewed'),
    'groundwater': dict(text='evals/groundwater_text.py', sources='evals/references-groundwater.json', pdf='output/pdf/ALMA-groundwater.pdf', top=300,
                        short='Where the wells already are', subject='Position-only baseline and planned tests for groundwater mapping',
                        status='Working paper, December 2026 · Not peer reviewed · Not yet reviewed by a hydrogeologist',
                        first='Working paper, December 2026 · Not peer reviewed · Not yet reviewed by a hydrogeologist')}
paper = PAPERS[sys.argv[1] if len(sys.argv) > 1 else 'leak']


def fonts():
    for name, file, weight in [('Body', 'Geist', 400), ('Bold', 'Geist', 640), ('Head', 'Geist', 560), ('Mono', 'GeistMono', 400)]:
        font = Font(f'public/fonts/{file}-Variable.woff2', recalcTimestamp=False)
        font.flavor = None
        instantiateVariableFont(font, {'wght': weight}, inplace=True)
        for record in font['name'].names:   # PDF viewers tell embedded fonts apart by name
            if record.nameID in (1, 4, 6, 16):
                record.string = f'ALMA{name}'
        out = BytesIO()
        font.save(out)
        out.seek(0)
        pdfmetrics.registerFont(TTFont(name, out))
    # Geist has no italic. Emphasis uses the bold weight.
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Body', boldItalic='Bold')


fonts()
style = lambda name, **k: ParagraphStyle(name, **{**dict(fontName='Body', fontSize=8.7, leading=12.1, textColor=HexColor(INK)), **k})
BODY = style('body', spaceAfter=6, splitLongWords=0)
LIST = style('list', parent=BODY, leftIndent=12, bulletIndent=0, bulletFontName='Body', bulletFontSize=8.7, spaceAfter=3.5)
H1 = style('h1', fontName='Bold', fontSize=11.2, leading=14, spaceBefore=9, spaceAfter=4.5)
H2 = style('h2', fontName='Bold', fontSize=9.1, leading=12, spaceBefore=4, spaceAfter=3)
NOTE = style('note', fontSize=7.5, leading=10, textColor=HexColor(GRAY), spaceBefore=5, spaceAfter=10)
EQ = style('eq', alignment=1, fontSize=8.8, leading=13, spaceBefore=2, spaceAfter=7)
REF = style('ref', fontSize=7.1, leading=9.2, leftIndent=16, bulletIndent=0, bulletFontName='Body', bulletFontSize=7.1, spaceAfter=2.6)
CELL = style('cell', fontSize=7.7, leading=9.8)
story, cited = [], []

# --- References. Only sources that were opened and checked. Numbered in order of first citation.
SOURCES = read(paper['sources'])


def cite(text):
    def number(match):
        out = []
        for key in match.group(1).split(','):
            key = key.strip()
            if key not in SOURCES:
                raise KeyError(key)
            if key not in cited:
                cited.append(key)
            out.append(f'<a href="#ref-{key}" color="{BLUE}">{cited.index(key) + 1}</a>')
        return '[' + ', '.join(out) + ']'
    return re.sub(r'\[@([^\]]+)\]', number, text)


p = lambda text, s=BODY: story.append(Paragraph(cite(text), s))


def heading(text, s):
    # Keep a heading with the first lines below it, and let the paragraph itself split.
    story.append(CondPageBreak(62))
    p(text, s)


h1 = lambda text: heading(text, H1)
h2 = lambda text: heading(text, H2)


def bullets(items, numbered=False):
    for i, text in enumerate(items, 1):
        story.append(Paragraph(cite(text), LIST, bulletText=f'{i}.' if numbered else '•'))
    story.append(Spacer(1, 3))


class Drawing(Flowable):
    """Draws downward from the top left corner of the column."""
    def __init__(self, height, paint):
        super().__init__()
        self.width, self.height, self.paint = COL, height, paint

    def wrap(self, *_):
        return self.width, self.height

    def text(self, x, y, s, size=7.6, font='Body', color=INK, align='l'):
        c = self.canv
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        {'l': c.drawString, 'r': c.drawRightString, 'c': c.drawCentredString}[align](x, self.height - y, s)

    def line(self, x0, y0, x1, y1, color=RULE, width=.6, dash=()):
        c = self.canv
        c.setStrokeColor(HexColor(color))
        c.setLineWidth(width)
        c.setDash(*dash) if dash else c.setDash()
        c.line(x0, self.height - y0, x1, self.height - y1)
        c.setDash()

    def dot(self, x, y, r, color, stroke=None):
        c = self.canv
        c.setFillColor(HexColor(color))
        c.setStrokeColor(HexColor(stroke or color))
        c.setLineWidth(.8)
        c.circle(x, self.height - y, r, stroke=1 if stroke else 0, fill=1)

    def draw(self):
        self.paint(self)


def figure(height, paint, caption):
    story.append(KeepTogether([Drawing(height, paint), Paragraph(cite(caption), NOTE)]))


def table(rows, widths, caption, right=()):
    data = [[Paragraph(f'<font name="Bold">{x}</font>' if not i else str(x), ParagraphStyle('c', parent=CELL, alignment=2 if j in right else 0))
             for j, x in enumerate(row)] for i, row in enumerate(rows)]
    t = Table(data, [w * COL for w in widths])
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LINEABOVE', (0, 0), (-1, 0), .9, HexColor(INK)),
                           ('LINEBELOW', (0, 0), (-1, 0), .5, HexColor(INK)), ('LINEBELOW', (0, 1), (-1, -2), .35, HexColor(RULE)),
                           ('LINEBELOW', (0, -1), (-1, -1), .9, HexColor(INK)), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                           ('RIGHTPADDING', (0, 0), (-1, -1), 5), ('TOPPADDING', (0, 0), (-1, -1), 3), ('BOTTOMPADDING', (0, 0), (-1, -1), 3.2)]))
    story.append(KeepTogether([Paragraph(cite(caption), style('cap', parent=NOTE, spaceBefore=4, spaceAfter=4)), t, Spacer(1, 10)]))


# --- Numbers. The groundwater paper reads its own at the top of its text.
one = lambda v: f'{v:.1f}'
per = lambda v: f'{100 * v:.0f}%'
if paper is PAPERS['leak']:
    shift, scores, plan = read('results/pipes/shift.json'), read('results/pipes/scores.json'), read('results/survey/plan.json')
    pumps = read('results/pumps/baseline/scores.json')
    A = shift['all']
    N = A['comparisons']
    near = {k: scores['splits'][k]['nearest'] for k in ('demand', 'layout', 'both')}
    local, offset, vote = scores['local']['H'], scores['calibration']['shift'], scores['calibration']['vote']
    row = lambda group, key, value: next(r for r in plan[group] if r[key] == value)
    held = lambda spread: row('repeat', 'repeat', spread)['held']['located']
    tail = lambda n, k, q: sum(comb(n, i) * q**i * (1 - q)**(n - i) for i in range(k, n + 1))
    assert (A['layout_exceeds_leak'], N, A['check']['same_leak_layout_exceeds']) == (29, 32, 25), 'Review the text'
    assert (shift['shape']['layout_exceeds_leak'], shift['shape']['check']['same_leak_layout_exceeds']) == (31, 26)
    assert (shift['hydrophone']['layout_exceeds_leak'], shift['hydrophone']['check']['same_leak_layout_exceeds']) == (32, 15)
    assert (shift['accelerometer']['layout_exceeds_leak'], shift['accelerometer']['check']['same_leak_layout_exceeds']) == (18, 25)
    assert [near[k]['false_alarms'] for k in near] == [1, 7, 8] and [near[k]['detected'] for k in near] == [32, 32, 31]
    assert (local['detected'], local['false_alarms'], offset['missed'], vote['missed']) == (19, 2, 27, 28)
    assert tail(20, 15, .5) < .05 and .9**29 < .05 and .85**20 < .05
    assert 2 * (17.708 / 29) ** .5 > 1.5   # 17.708 is the lower 5% point of chi-square with 29 degrees of freedom

# --- Text
exec(compile(Path(paper['text']).read_text(), paper['text'], 'exec'))

h1('References')
for i, key in enumerate(cited, 1):
    s = SOURCES[key]
    link = f' <a href="{s["url"]}" color="{BLUE}">{s.get("label", s["url"].replace("https://", ""))}</a>'
    depth = f' <font color="{GRAY}">{s["read"]}</font>' if 'read' in s else ''   # how far the source was read
    story.append(Paragraph(f'<a name="ref-{key}"/>{s["text"]}{link}{depth}', REF, bulletText=f'{i}.'))
unused = set(SOURCES) - set(cited)
if unused:
    raise ValueError(f'Uncited sources: {unused}')

# --- Pages
TOP = paper['top']


def furniture(c, doc):
    c.setFont('Body', 7.4)
    c.setFillColor(HexColor(GRAY))
    if doc.page > 1:
        c.drawString(EDGE, H - 32, f'Zoghlami · {paper["short"]}')
        c.drawRightString(W - EDGE, H - 32, paper['status'])
        c.setStrokeColor(HexColor(RULE))
        c.setLineWidth(.5)
        c.line(EDGE, H - 38, W - EDGE, H - 38)
    c.drawCentredString(W / 2, 26, str(doc.page))


def first(c, doc):
    mark(c, EDGE, H - 62, 21)
    c.setFillColor(HexColor(INK))
    c.setFont('Bold', 12)
    c.drawString(EDGE + 27, H - 57, 'ALMA')
    c.setFont('Body', 7.8)
    c.setFillColor(HexColor(GRAY))
    c.drawRightString(W - EDGE, H - 55, paper['first'])
    furniture(c, doc)


doc = BaseDocTemplate(paper['pdf'], pagesize=A4, invariant=1, title=TITLE, author='Wassim Zoghlami',
                      subject=paper['subject'], keywords=KEYWORDS)
frame = lambda i, top, name: Frame(EDGE + i * (COL + GAP), 42, COL, H - 42 - top, 0, 0, 0, 0, id=name)
doc.addPageTemplates([
    PageTemplate('first', [Frame(EDGE, H - 74 - TOP, W - 2 * EDGE, TOP, 0, 0, 0, 0, id='title'), frame(0, 74 + TOP + 10, 'a'), frame(1, 74 + TOP + 10, 'b')], onPage=first),
    PageTemplate('rest', [frame(0, 52, 'c'), frame(1, 52, 'd')], onPage=furniture)])
front = [Paragraph(TITLE, style('t', fontName='Head', fontSize=21, leading=25.5, spaceAfter=10)),
         Paragraph(f'<a href="https://de.linkedin.com/in/wassimzoghlami" color="{BLUE}"><font name="Bold">Wassim Zoghlami</font></a>', style('a', fontSize=10.5, leading=14)),
         Paragraph(f'Project ALMA · <a href="https://github.com/Wassimply/project-alma" color="{BLUE}">github.com/Wassimply/project-alma</a>', style('b', fontSize=8.6, leading=12, textColor=HexColor(GRAY), spaceAfter=10)),
         Paragraph(f'<font name="Bold">Abstract.</font> {cite(ABSTRACT)}', style('abs', fontSize=9.2, leading=13.2, spaceAfter=7)),
         Paragraph(f'<font name="Bold">Keywords.</font> {KEYWORDS}', style('k', fontSize=8.2, leading=11, textColor=HexColor(GRAY))),
         FrameBreak(), NextPageTemplate('rest')]
doc.build(front + story)
print(Path(paper['pdf']).name, doc.page, 'pages,', len(cited), 'references')
