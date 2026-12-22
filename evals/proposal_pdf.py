"""Typeset research/PROPOSAL.md as output/pdf/ALMA-groundwater-proposal.pdf.

    python evals/proposal_pdf.py

Run from the repository root with reportlab 4, fonttools and brotli. The Markdown file is the only source of the text.
It may hold headings, paragraphs, lists, block quotes, tables, bold, emphasis, code and links. Anything else stops the
build, so that nothing is dropped in silence. The build is repeatable byte for byte."""
from io import BytesIO
from pathlib import Path
from posixpath import normpath
from xml.sax.saxutils import escape
import re
from fontTools.ttLib import TTFont as Font
from fontTools.varLib.instancer import instantiateVariableFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, CondPageBreak, Frame, KeepTogether, PageTemplate, Paragraph, Spacer, Table, TableStyle

from mark import mark

SOURCE, OUT = 'research/PROPOSAL.md', 'output/pdf/ALMA-groundwater-proposal.pdf'
REPOSITORY = 'https://github.com/Wassimply/project-alma'
STATUS = 'Research proposal, draft, December 2026 · Not peer reviewed · No experiment has started'
INK, GRAY, BLUE, RULE = '#171818', '#5d6064', '#2E3AE8', '#d5d8df'
W, H = A4
EDGE = 58
WIDTH = W - 2 * EDGE
PAD = 9   # space to the right of a table column


def fonts():
    """The same cuts of Geist as paper.py, which cannot be imported because it builds a paper when it runs."""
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
    pdfmetrics.registerFontFamily('Body', normal='Body', bold='Bold', italic='Head', boldItalic='Bold')


fonts()
style = lambda name, **k: ParagraphStyle(name, **{**dict(fontName='Body', fontSize=9.6, leading=14, textColor=HexColor(INK), splitLongWords=0, allowWidows=0, allowOrphans=0), **k})
BODY = style('body', spaceAfter=7)
LIST = style('list', leftIndent=15, bulletIndent=0, bulletFontName='Body', bulletFontSize=9.6, spaceAfter=4)
QUOTE = style('quote', fontName='Head', fontSize=11.4, leading=16.4, leftIndent=14, rightIndent=20, spaceBefore=3, spaceAfter=11)
HEADS = {2: style('h2', fontName='Bold', fontSize=14, leading=18, spaceBefore=15, spaceAfter=6),
         3: style('h3', fontName='Bold', fontSize=10.8, leading=14.5, spaceBefore=9, spaceAfter=4.5)}
CELL = style('cell', fontSize=8.3, leading=11.3)


def address(url):
    """Relative links point into the repository."""
    return url if re.match(r'https?://|mailto:', url) else f'{REPOSITORY}/blob/main/{normpath("research/" + url)}'


def inline(text):
    """Markdown inside a line, as ReportLab markup. Geist has no italic, so emphasis uses the medium weight."""
    if re.search(r'!\[|<\w', text):
        raise ValueError(f'Images and HTML are not supported: {text[:80]}')
    text = re.sub(r'(?<![^\s(\[*])"', '“', text).replace('"', '”').replace("'", '’')
    text = escape(text)
    text = re.sub(r'`([^`]+)`', r'<font name="Mono" size="-1">\1</font>', text)
    text = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: f'<a href="{address(m[2])}" color="{BLUE}">{m[1]}</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<font name="Bold">\1</font>', text)
    return re.sub(r'(?<![\w*])\*([^*]+)\*(?![\w*])', r'<font name="Head">\1</font>', text)


def blocks(text):
    """Split Markdown into (kind, content) pairs."""
    out, joined = [], False   # joined: the next plain line carries on the block above
    for line in text.splitlines():
        bare = line.strip()
        if bare.startswith('```'):
            raise ValueError('Code blocks are not supported')
        if not bare:
            joined = False
        elif match := re.match(r'(#+) (.+)', bare):
            out.append((f'h{len(match[1])}', match[2]))
            joined = False
        elif bare.startswith('|'):
            if not joined or out[-1][0] != 'table':
                out.append(('table', []))
            out[-1][1].append([cell.strip() for cell in re.split(r'(?<!\\)\|', bare.strip('|'))])
            joined = True
        elif match := re.match(r'(>|[-*]|\d+\.) (.+)', bare):
            kind = {'>': 'quote', '-': 'bullet', '*': 'bullet'}.get(match[1], 'number')
            if kind == 'quote' and joined and out[-1][0] == 'quote':
                out[-1] = 'quote', f'{out[-1][1]} {match[2]}'
            else:
                out.append((kind, match[2] if kind != 'number' else (match[1], match[2])))
            joined = True
        elif joined or (line.startswith('  ') and out and out[-1][0] in ('bullet', 'number')):
            kind, content = out[-1]
            out[-1] = kind, (content[0], f'{content[1]} {bare}') if kind == 'number' else f'{content} {bare}'
        else:
            out.append(('text', bare))
            joined = True
    return out


def column_widths(cells):
    """Room for the longest word in each column. The rest goes, bit by bit, where it saves the most lines."""
    plain = lambda cell: re.sub(r'<[^>]+>', '', cell).replace('&amp;', '&')
    wide = lambda s: pdfmetrics.stringWidth(s, 'Bold', CELL.fontSize)
    text = [[wide(plain(cell)) for cell in row] for row in cells]
    widths = [max(wide(word) for cell in column for word in plain(cell).split() or ['']) + PAD + 1 for column in zip(*cells)]
    if sum(widths) > WIDTH:
        raise ValueError(f'The words in this table are too long for the page: {cells[0]}')

    def height(w):   # close to the lines in the tallest cell of each row, but smooth, so that every step counts
        return sum(sum((t / (v - PAD)) ** 4 for t, v in zip(row, w)) ** .25 for row in text)
    while WIDTH - sum(widths) > 4:
        widths = min(([v + 4 * (i == j) for i, v in enumerate(widths)] for j in range(len(widths))), key=height)
    widths[-1] += WIDTH - sum(widths)
    return widths


def table(rows):
    """The table, and the height of its first three rows, which stay with the line above it."""
    if not all(re.fullmatch(r':?-+:?', cell) for cell in rows[1]) or len({len(row) for row in rows}) != 1:
        raise ValueError(f'Not a well-formed table: {rows[0]}')
    cells = [[inline(cell) for cell in row] for row in [rows[0]] + rows[2:]]
    data = [[Paragraph(f'<font name="Bold">{cell}</font>' if not i else cell, CELL) for cell in row] for i, row in enumerate(cells)]
    t = Table(data, column_widths(cells), repeatRows=1)
    t.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LINEABOVE', (0, 0), (-1, 0), .9, HexColor(INK)), ('LINEBELOW', (0, 0), (-1, 0), .5, HexColor(INK)),
                           ('LINEBELOW', (0, 1), (-1, -2), .35, HexColor(RULE)), ('LINEBELOW', (0, -1), (-1, -1), .9, HexColor(INK)), ('LINEBELOW', (0, 'splitlast'), (-1, 'splitlast'), .35, HexColor(RULE)),
                           ('LEFTPADDING', (0, 0), (-1, -1), 0), ('RIGHTPADDING', (0, 0), (-1, -1), PAD), ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 5)]))
    height = t.wrap(WIDTH, H)[1]
    return [KeepTogether([Spacer(1, 3), t]) if height < 160 else t, Spacer(1, 12)], height if height < 160 else sum(t._rowHeights[:3])


class Heading(Paragraph):
    """A heading that also appears in the reader's outline."""
    def __init__(self, text, level):
        super().__init__(inline(text), HEADS[level])
        self.level, self.label = level - 2, re.sub(r'[*`]', '', text)

    def draw(self):
        key = f'h-{self.label}'
        self.canv.bookmarkHorizontal(key, 0, self.height + 8)
        self.canv.addOutlineEntry(self.label, key, self.level, closed=False)
        super().draw()


parts = blocks(Path(SOURCE).read_text())
kinds = [kind for kind, _ in parts]
at = parts.index(('h2', 'Title'))   # the section that holds the title becomes the title of the page
if kinds[:at + 2] != ['h1', 'text', 'h2', 'text']:
    raise ValueError('Expected a heading, the status of the draft and then the title')
KICKER, NOTE, TITLE = parts[0][1], parts[1][1], parts[at + 1][1].strip('*')
story = [Paragraph(f'<font name="Bold" color="{BLUE}">{inline(KICKER)}</font>', style('kicker', fontSize=10.5, leading=14, spaceAfter=5)),
         Paragraph(inline(TITLE), style('title', fontName='Head', fontSize=20.5, leading=25.5, spaceAfter=11)),
         Paragraph(f'<a href="https://de.linkedin.com/in/wassimzoghlami" color="{BLUE}"><font name="Bold">Wassim Zoghlami</font></a>', style('author', fontSize=10.5, leading=14)),
         Paragraph(f'Project ALMA · <a href="{REPOSITORY}" color="{BLUE}">{REPOSITORY.replace("https://", "")}</a>', style('project', fontSize=8.8, leading=12, textColor=HexColor(GRAY), spaceAfter=11)),
         Paragraph(inline(NOTE), style('note', textColor=HexColor(GRAY), fontSize=9.2, leading=13.2, spaceAfter=4))]
tables = {i: table(content) for i, (kind, content) in enumerate(parts) if kind == 'table'}
for i, (kind, content) in enumerate(parts[at + 2:], at + 2):
    following = kinds[i + 1] if i + 1 < len(kinds) else ''
    below = tables[i + 1][1] if following == 'table' else 0
    if kind in ('h2', 'h3'):
        story += [CondPageBreak(below + 45 if below else 92), Heading(content, int(kind[1]))]
    elif kind == 'table':
        story += tables[i][0]
    elif kind in ('bullet', 'number'):
        mark_, words = ('•', content) if kind == 'bullet' else content
        story.append(Paragraph(inline(words), LIST, bulletText=mark_))
        if following != kind:
            story.append(Spacer(1, 5))
    elif kind in ('text', 'quote'):
        block = Paragraph(inline(content), QUOTE if kind == 'quote' else BODY)
        if following in ('table', 'bullet', 'number'):   # do not leave the sentence that opens a list or table behind
            story.append(CondPageBreak(block.wrap(WIDTH, H)[1] + (below + 12 if below else 34)))
        story.append(block)
    else:
        raise ValueError(f'Unsupported heading level: {content}')


def furniture(c, doc):
    c.setFillColor(HexColor(GRAY))
    if doc.page == 1:
        mark(c, EDGE, H - 62, 21)
        c.setFillColor(HexColor(INK))
        c.setFont('Bold', 12)
        c.drawString(EDGE + 27, H - 57, 'ALMA')
        c.setFillColor(HexColor(GRAY))
        c.setFont('Body', 7.8)
        c.drawRightString(W - EDGE, H - 55, STATUS)
    else:
        c.setFont('Body', 7.4)
        c.drawString(EDGE, H - 32, 'Zoghlami · Project ALMA')
        c.drawRightString(W - EDGE, H - 32, STATUS)
        c.setStrokeColor(HexColor(RULE))
        c.setLineWidth(.5)
        c.line(EDGE, H - 38, W - EDGE, H - 38)
    c.setFont('Body', 7.4)
    c.drawCentredString(W / 2, 26, str(doc.page))


doc = BaseDocTemplate(OUT, pagesize=A4, invariant=1, title=TITLE, author='Wassim Zoghlami', subject=STATUS,
                      keywords='groundwater, borehole yield, satellites, geology, geophysics, Middle East and North Africa')
frame = lambda top, name: Frame(EDGE, 46, WIDTH, H - 46 - top, 0, 0, 0, 0, id=name)
doc.addPageTemplates([PageTemplate('first', [frame(86, 'a')], onPage=furniture, autoNextPageTemplate='rest'), PageTemplate('rest', [frame(56, 'b')], onPage=furniture)])
doc.build(story)
print(Path(OUT).name, doc.page, 'pages')
