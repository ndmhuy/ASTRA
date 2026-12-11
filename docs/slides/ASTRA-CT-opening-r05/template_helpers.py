"""Native ASTRA CT template helpers for r05 fragment authors.

Run with /private/tmp/astra-ct-pptx-venv/bin/python (python-pptx 1.0.2).
New decks use the actual supplied template's masters, layouts and theme.
Coordinates are inches; font sizes are points. Helpers never rasterize text.
"""
from __future__ import annotations

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

TEMPLATE = Path('/Users/huynguyen/Downloads/astra-ct-template.pptx')
WIDTH, HEIGHT = 13.3333333333, 7.5
SW, SH = WIDTH, HEIGHT
MARGIN, GAP = 0.6, 0.3
LEFT, RIGHT = MARGIN, WIDTH - MARGIN
CONTENT_TOP, CONTENT_BOTTOM = 1.95, 5.95
TITLE_FONT, BODY_FONT = 'Cambria', 'Calibri'
INK, MUTED, RULE, WHITE, NEUTRAL = '0F172A', '475569', 'CBD5E1', 'FFFFFF', 'F1F5F9'
PALETTE = {
    'problem': {'dark': '881337', 'mid': 'BE123C', 'tint': 'FCE5EA', 'layout': 'PILLAR_PROBLEM', 'label': 'PROBLEM DEFINITION'},
    'decomposition': {'dark': '1E3A8A', 'mid': '1D4ED8', 'tint': 'E6EDFC', 'layout': 'PILLAR_DECOMP', 'label': '01   DECOMPOSITION'},
    'pattern': {'dark': '064E3B', 'mid': '0B7A5E', 'tint': 'E1F3EC', 'layout': 'PILLAR_PATTERN', 'label': '02   PATTERN RECOGNITION'},
    'abstraction': {'dark': '78350F', 'mid': 'B45309', 'tint': 'FCEEDB', 'layout': 'PILLAR_ABSTRACT', 'label': '03   ABSTRACTION'},
    'algorithm': {'dark': '4C1D95', 'mid': '6D28D9', 'tint': 'ECE6FA', 'layout': 'PILLAR_ALGO', 'label': '04   ALGORITHMIC DESIGN'},
    'neutral': {'dark': '1E293B', 'mid': '475569', 'tint': 'ECEFF3', 'layout': 'NEUTRAL', 'label': ''},
}
ALIASES = {'formal': 'problem', 'io': 'problem', 'decomp': 'decomposition', 'patterns': 'pattern', 'abstract': 'abstraction', 'algo': 'algorithm'}
COLORS = PALETTE


def pillar_style(pillar='neutral'):
    return PALETTE[ALIASES.get(pillar, pillar)]


def rgb(value):
    return RGBColor.from_string(value.lstrip('#'))


def new_presentation(template=TEMPLATE):
    """Load actual template; remove its 19 example slides only in memory."""
    prs = Presentation(str(template))
    for item in list(prs.slides._sldIdLst):
        prs.part.drop_rel(item.rId)
        prs.slides._sldIdLst.remove(item)
    return prs


new_deck = new_presentation


def get_layout(prs, name):
    for master in prs.slide_masters:
        for layout in master.slide_layouts:
            if layout.name == name:
                return layout
    raise ValueError(f'Template layout not found: {name}')


def _font(run, size, bold=False, color=INK, font=BODY_FONT, italic=False):
    run.font.name, run.font.size = font, Pt(size)
    run.font.bold, run.font.italic = bold, italic
    run.font.color.rgb = rgb(color)


def add_text(slide, text, x, y, w, h, size=16, bold=False, color=INK,
             font=BODY_FONT, align='left', margin=0, valign='top', name=None,
             italic=False):
    """Editable textbox. New body text must remain >=14pt; captions >=11pt."""
    shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shape.name = name
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(margin)
    tf.margin_top = tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = {'top': MSO_ANCHOR.TOP, 'middle': MSO_ANCHOR.MIDDLE, 'bottom': MSO_ANCHOR.BOTTOM}[valign]
    for i, line in enumerate(str(text).split('\n')):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = {'left': PP_ALIGN.LEFT, 'center': PP_ALIGN.CENTER, 'right': PP_ALIGN.RIGHT}[align]
        p.space_before, p.space_after = Pt(0), Pt(3)
        r = p.add_run(); r.text = line
        _font(r, size, bold, color, font, italic)
    return shape


text = add_text


def add_shape(slide, x, y, w, h, fill=NEUTRAL, line=RULE,
              kind=MSO_AUTO_SHAPE_TYPE.RECTANGLE, radius=False, name=None):
    if radius:
        kind = MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE
    shape = slide.shapes.add_shape(kind, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        shape.name = name
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid(); shape.fill.fore_color.rgb = rgb(fill)
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = rgb(line); shape.line.width = Pt(1)
    return shape


rect = add_shape


def add_arrow(slide, x1, y1, x2, y2, color=MUTED, width=1.5):
    s = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    s.line.color.rgb, s.line.width = rgb(color), Pt(width)
    end = OxmlElement('a:tailEnd'); end.set('type', 'triangle')
    s._element.spPr.get_or_add_ln().append(end)
    return s


def add_panel(slide, title, body, x, y, w, h, pillar='neutral', body_size=16):
    p = pillar_style(pillar)
    box = add_shape(slide, x, y, w, h, p['tint'], None)
    add_text(slide, title, x+.18, y+.12, w-.36, .42, 20, True, p['dark'], TITLE_FONT)
    add_text(slide, body, x+.18, y+.68, w-.36, h-.80, body_size, color=p['dark'])
    return box


def add_table(slide, headers, rows, x, y, w, h, pillar='neutral',
              widths=None, size=14, header_size=14):
    """Native editable PowerPoint table; no screenshot or text-grid imitation."""
    p = pillar_style(pillar)
    table = slide.shapes.add_table(len(rows)+1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h)).table
    if widths:
        if len(widths) != len(headers) or abs(sum(widths)-w) > .02:
            raise ValueError('Column widths must cover table width.')
        for col, width in zip(table.columns, widths):
            col.width = Inches(width)
    for ri, row in enumerate([headers]+list(rows)):
        if len(row) != len(headers):
            raise ValueError('Table row has incorrect column count.')
        for ci, value in enumerate(row):
            cell = table.cell(ri, ci)
            cell.text = str(value)
            cell.margin_left = cell.margin_right = Inches(.12)
            cell.margin_top = cell.margin_bottom = Inches(.08)
            cell.vertical_anchor = MSO_ANCHOR.TOP
            cell.fill.solid(); cell.fill.fore_color.rgb = rgb(p['mid'] if ri == 0 else (p['tint'] if ri % 2 else WHITE))
            for para in cell.text_frame.paragraphs:
                para.space_after = Pt(3)
                for run in para.runs:
                    _font(run, header_size if ri == 0 else size, ri == 0, WHITE if ri == 0 else p['dark'])
    return table


def add_notes(slide, value, append=False):
    tf = slide.notes_slide.notes_text_frame
    if tf is None:
        raise ValueError('Notes body is unavailable.')
    tf.text = ((tf.text.rstrip()+'\n\n') if append and tf.text.strip() else '') + str(value)


def add_footer(slide, level='L1', slide_number=None):
    # Template layout supplies the ASTRA footer and slide-number field.
    value = str(level)
    add_text(slide, value, 10.55, 6.98, .38, .30, 12, color=MUTED, name='ASTRA level')
    n = int(value[1]) if len(value) == 2 and value[0] == 'L' and value[1].isdigit() else 0
    for i in range(5):
        add_shape(slide, 10.97+i*.18, 7.065, .08, .08,
                  INK if i < n else RULE, None, MSO_AUTO_SHAPE_TYPE.OVAL)
    if slide_number is not None:
        # Content overlay at template number position, useful for fragment labels.
        add_shape(slide, 12.16, 6.96, .58, .34, WHITE, None)
        add_text(slide, str(slide_number), 12.18, 6.98, .55, .30, 12, color=MUTED, align='right')


def add_takeaway(slide, takeaway, transition='', pillar='neutral'):
    p = pillar_style(pillar)
    add_shape(slide, .6, 6.05, 12.13, .49, p['tint'], None, name='ASTRA conclusion band')
    add_text(slide, takeaway, .76, 6.12, 11.81, .36, 16, True, p['dark'], name='ASTRA takeaway')
    if transition:
        add_text(slide, transition, .6, 6.60, 12.13, .30, 14, color=MUTED, name='ASTRA transition')


def add_slide(prs, title, description='', pillar='neutral', level='L1',
              slide_number=None, takeaway='', transition='', notes=''):
    """Actual template layout with explicit connection, message and transition."""
    p = pillar_style(pillar)
    slide = prs.slides.add_slide(get_layout(prs, p['layout']))
    title_shape = slide.shapes.title
    if title_shape is not None:
        title_shape.text = title
        title_shape.left, title_shape.top = Inches(.6), Inches(.5)
        title_shape.width, title_shape.height = Inches(9.3 if pillar != 'neutral' else 12.13), Inches(1.1)
        for para in title_shape.text_frame.paragraphs:
            for run in para.runs:
                _font(run, 30, True, INK, TITLE_FONT)
    else:
        add_text(slide, title, .6, .5, 9.3 if pillar != 'neutral' else 12.13, 1.1, 30, True, INK, TITLE_FONT, name='ASTRA title')
    if description:
        add_text(slide, description, .6, 1.43, 12.13, .45, 16, color=MUTED, name='ASTRA connecting description')
    add_footer(slide, level, slide_number)
    if takeaway or transition:
        add_takeaway(slide, takeaway, transition, pillar)
    if notes:
        add_notes(slide, notes)
    return slide


def check_bounds(prs):
    issues = []
    for i, slide in enumerate(prs.slides, 1):
        for shape in slide.shapes:
            if shape.left < -100 or shape.top < -100 or shape.left + shape.width > prs.slide_width + 100 or shape.top + shape.height > prs.slide_height + 100:
                issues.append({'slide': i, 'shape': shape.name, 'issue': 'outside slide bounds'})
    return issues


def save(prs, output):
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    issues = check_bounds(prs)
    if issues:
        raise ValueError(f'Out-of-bounds shapes: {issues[:5]}')
    prs.save(str(output))
    return output
