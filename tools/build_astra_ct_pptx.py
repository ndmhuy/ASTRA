#!/usr/bin/env python3
"""Build the frozen ASTRA Markdown as editable, measured PowerPoint objects.

Run with /private/tmp/astra-ct-pptx-venv/bin/python. Pandoc supplies its JSON
AST only; python-pptx owns every layout decision. No source/notes are changed.
The build fails on unsupported content, missing text, or overlapping geometry.
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass, replace
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

from PIL import ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Pt


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = ROOT / "docs/slides/ASTRA-CT-final/ASTRA-CT-slides.md"
DEFAULT_OUTPUT = DEFAULT_SOURCE.with_name("ASTRA-CT-final.pptx")
SW, SH = 960.0, 540.0  # 13 1/3 × 7 1/2 in; native 16:9
LEFT, RIGHT = 36.0, 36.0
WIDTH = SW - LEFT - RIGHT
BODY_SIZE, TITLE_SIZE = 20.0, 28.0
CONTENT_BOTTOM = 505.0
NAVY, INK = "17324D", "213547"
TEAL, MUTED = "007F86", "637381"
PALE, RULE, WHITE = "EAF4F4", "DCE5EC", "FFFFFF"
FONT_FILES = {
    (False, False): "/System/Library/Fonts/Supplemental/Arial.ttf",
    (True, False): "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    (False, True): "/System/Library/Fonts/Supplemental/Arial Italic.ttf",
    (True, True): "/System/Library/Fonts/Supplemental/Arial Bold Italic.ttf",
}


@dataclass(frozen=True)
class Span:
    text: str
    bold: bool = False
    italic: bool = False


@dataclass
class Element:
    kind: str
    spans: list[Span] | None = None
    rows: list[list[list[Span]]] | None = None
    prefix: str = ""
    aligns: list[str] | None = None


def plain(spans):
    return "".join(s.text for s in spans)


def unicode_math(value):
    """The frozen source uses elementary inline formulae, kept editable."""
    value = value.replace("\\left", "").replace("\\right", "")
    for key, text in {"\\times": "×", "\\cdot": "·", "\\geq": "≥",
                      "\\leq": "≤", "\\neq": "≠", "\\to": "→"}.items():
        value = value.replace(key, text)
    supers = str.maketrans("0123456789+-=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿ")
    value = re.sub(r"\^\{([0-9+\-=()n]+)\}|\^([0-9n])",
                   lambda m: (m.group(1) or m.group(2)).translate(supers), value)
    value = value.replace("'", "′")
    if "\\" in value or "^" in value or "{" in value:
        raise ValueError(f"Unsupported math; add an explicit Unicode conversion: {value}")
    return value


def inlines(nodes, bold=False, italic=False):
    out = []
    for node in nodes:
        typ, content = node["t"], node.get("c")
        if typ == "Str":
            out.append(Span(content, bold, italic))
        elif typ in ("Space", "SoftBreak"):
            out.append(Span(" ", bold, italic))
        elif typ == "LineBreak":
            out.append(Span("\n", bold, italic))
        elif typ in ("Strong", "Emph", "Underline", "Strikeout", "SmallCaps"):
            out += inlines(content, bold or typ == "Strong", italic or typ == "Emph")
        elif typ == "Code":
            out.append(Span(content[1], bold, italic))
        elif typ == "Math":
            out.append(Span(unicode_math(content[1]), bold, italic))
        elif typ in ("Link", "Image"):
            if typ == "Image":
                raise ValueError("An image requires a deliberate editable layout")
            out += inlines(content[1], bold, italic)
        elif typ == "Quoted":
            out.append(Span("“", bold, italic))
            out += inlines(content[1], bold, italic)
            out.append(Span("”", bold, italic))
        elif typ == "Span":
            out += inlines(content[1], bold, italic)
        else:
            raise ValueError(f"Unsupported inline node: {typ}")
    return out


def cell_spans(cell):
    if cell[2:4] != [1, 1]:
        raise ValueError("Merged source cells require explicit handling")
    result = []
    for block in cell[4]:
        if block["t"] not in ("Para", "Plain"):
            raise ValueError(f"Unsupported table block {block['t']}")
        if result:
            result.append(Span("\n"))
        result += inlines(block["c"])
    return result


def parse_block(block):
    typ, content = block["t"], block.get("c")
    if typ in ("Para", "Plain"):
        return [Element("paragraph", spans=inlines(content))]
    if typ in ("OrderedList", "BulletList"):
        entries = content[1] if typ == "OrderedList" else content
        first = content[0][0] if typ == "OrderedList" else 1
        result = []
        for i, entry in enumerate(entries, first):
            if len(entry) != 1 or entry[0]["t"] not in ("Para", "Plain"):
                raise ValueError("Nested list needs explicit layout")
            result.append(Element("list", spans=inlines(entry[0]["c"]),
                                  prefix=f"{i}. " if typ == "OrderedList" else "• "))
        return result
    if typ == "Table":
        head, bodies, foot = content[3], content[4], content[5]
        raw_rows = list(head[1])
        for body in bodies:
            raw_rows += body[2] + body[3]
        raw_rows += foot[1]
        rows = [[cell_spans(cell) for cell in row[1]] for row in raw_rows]
        return [Element("table", rows=rows,
                        aligns=[col[0]["t"] for col in content[2]])]
    raise ValueError(f"Unsupported block: {typ}")


def read_source(source):
    raw = subprocess.check_output(["pandoc", str(source), "--to=json"])
    ast = json.loads(raw)
    sections = []
    for block in ast["blocks"]:
        if block["t"] == "Header" and block["c"][0] == 1:
            sections.append((inlines(block["c"][2]), []))
        else:
            if not sections:
                raise ValueError("Content before the first slide heading")
            sections[-1][1].extend(parse_block(block))
    meta = ast["meta"]
    cover_title = inlines(meta["title"]["c"], bold=True)
    author = []
    for item in meta["author"]["c"]:
        if author:
            author.append(Span(" · "))
        author += inlines(item["c"])
    return cover_title, author, inlines(meta["date"]["c"]), sections


@lru_cache(maxsize=32)
def pil_font(size, bold, italic):
    path = FONT_FILES[(bold, italic)]
    if not Path(path).exists():
        style = "Bold Italic" if bold and italic else "Bold" if bold else "Italic" if italic else "Regular"
        path = subprocess.check_output(["fc-match", f"Arial:style={style}", "-f", "%{file}"], text=True)
    return ImageFont.truetype(path, round(size * 4))


@lru_cache(maxsize=16384)
def char_width(char, size, bold, italic):
    return pil_font(size, bold, italic).getlength(char) / 4.0


def compact_chars(chars):
    result = []
    for char, bold, italic in chars:
        if result and (result[-1].bold, result[-1].italic) == (bold, italic):
            prev = result[-1]
            result[-1] = replace(prev, text=prev.text + char)
        else:
            result.append(Span(char, bold, italic))
    return result


def wrap(spans, width, size=BODY_SIZE):
    """Explicit soft breaks, measured in actual Arial; 5% renderer reserve."""
    capacity = width * .95
    chars = [(char, s.bold, s.italic) for s in spans for char in s.text]
    lines, line, used = [], [], 0.0
    for char, bold, italic in chars:
        if char == "\n":
            lines.append(compact_chars(line))
            line, used = [], 0.0
            continue
        advance = char_width(char, size, bold, italic)
        if used + advance > capacity and line:
            spaces = [i for i, unit in enumerate(line) if unit[0].isspace()]
            if spaces:
                at = spaces[-1]
                lines.append(compact_chars(line[:at]))
                line = line[at + 1:]
                used = sum(char_width(*unit[:1], size, *unit[1:]) for unit in line)
            else:
                lines.append(compact_chars(line))
                line, used = [], 0.0
        if char.isspace() and not line:
            continue
        line.append((char, bold, italic))
        used += advance
    if line or not lines:
        lines.append(compact_chars(line))
    return lines


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def rgb(value):
    return RGBColor.from_string(value)


def add_fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = rgb(color)
    shape.line.fill.background()


def set_text(frame, lines, size, line_height, color=INK):
    frame.clear()
    frame.margin_left = frame.margin_right = Pt(0)
    frame.margin_top = frame.margin_bottom = Pt(0)
    frame.word_wrap = False  # all breaks are measured, never implicit shrink-to-fit
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = MSO_ANCHOR.TOP
    p = frame.paragraphs[0]
    p.line_spacing = Pt(line_height)
    p.space_before = p.space_after = Pt(0)
    p.font.name = "Arial"
    p.font.size = Pt(size)
    p.font.color.rgb = rgb(color)
    # Keep language and default Latin/East Asian faces explicit for Office/LO.
    p._p.get_or_add_pPr().set("latinLnBrk", "0")
    for index, spans in enumerate(lines):
        if index:
            p.add_line_break()
        for span in spans:
            run = p.add_run()
            run.text = span.text
            run.font.name = "Arial"
            run.font.size = Pt(size)
            run.font.bold = span.bold
            run.font.italic = span.italic
            run.font.color.rgb = rgb(color)
            rpr = run._r.get_or_add_rPr()
            rpr.set("lang", "vi-VN")
            for tag in ("a:ea", "a:cs"):
                face = OxmlElement(tag)
                face.set("typeface", "Arial")
                rpr.append(face)


class Builder:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = Pt(SW), Pt(SH)
        self.prs.core_properties.title = "ASTRA: Từ yêu cầu đến đề có thể kiểm chứng"
        self.prs.core_properties.author = "Nhóm ASTRA"
        self.expected, self.actual, self.receipts = [], [], []

    def new_slide(self, number, total):
        slide = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = rgb(WHITE)
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(LEFT), Pt(23), Pt(34), Pt(4))
        add_fill(bar, TEAL)
        self.text(slide, [Span("ASTRA · Computational Thinking")], LEFT, 518, 700, 16, 11, 13, MUTED)
        self.text(slide, [Span(f"{number:02d} / {total:02d}")], 863, 518, 61, 16, 11, 13, MUTED)
        return slide

    def text(self, slide, spans, x, y, w, h, size=BODY_SIZE, lh=25, color=INK, lines=None, audit=False):
        shape = slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h))
        wrapped = lines if lines is not None else wrap(spans, w, size)
        set_text(shape.text_frame, wrapped, size, lh, color)
        if audit:
            self.expected.append(norm(plain(spans)))
            self.actual.append(norm(shape.text))
        return shape

    def table_widths(self, element, line_height, padding):
        count = len(element.rows[0])
        cache = {}

        def score(widths):
            key = tuple(widths)
            if key in cache:
                return cache[key]
            row_lines = [max(len(wrap([replace(s, bold=(s.bold or ri == 0)) for s in cell],
                                      widths[ci] - padding * 2))
                             for ci, cell in enumerate(row))
                         for ri, row in enumerate(element.rows)]
            # Minimize physical row heights, then total line count as tie breaker.
            total_lines = sum(len(wrap(cell, widths[ci] - padding * 2))
                              for row in element.rows for ci, cell in enumerate(row))
            cache[key] = (sum(row_lines), total_lines)
            return cache[key]

        minimum = 118 if count <= 3 else 110
        widths = [WIDTH / count] * count
        for step in (36, 18, 9, 3):
            for _ in range(50):
                current, best, chosen = score(widths), score(widths), None
                for src in range(count):
                    for dst in range(count):
                        if src == dst or widths[src] - step < minimum:
                            continue
                        candidate = widths.copy()
                        candidate[src] -= step
                        candidate[dst] += step
                        value = score(candidate)
                        if value < best:
                            best, chosen = value, candidate
                if chosen is None:
                    break
                widths = chosen
        return widths

    def plan(self, elements, line_height, gap, pad):
        result = []
        for element in elements:
            if element.kind == "table":
                widths = self.table_widths(element, line_height, pad)
                wrapped, heights = [], []
                for ri, row in enumerate(element.rows):
                    row_wrapped = [wrap([replace(s, bold=s.bold or ri == 0) for s in cell],
                                        widths[ci] - 2 * pad) for ci, cell in enumerate(row)]
                    heights.append(max(len(lines) for lines in row_wrapped) * line_height + 2 * pad + 3)
                    wrapped.append(row_wrapped)
                result.append({"element": element, "h": sum(heights), "widths": widths,
                               "row_heights": heights, "wrapped": wrapped})
            else:
                spans = ([Span(element.prefix)] if element.prefix else []) + element.spans
                callout = plain(spans).startswith(("Thông điệp:", "Kết luận:"))
                inset = pad + 5 if callout else 0
                lines = wrap(spans, WIDTH - 2 * inset)
                height = len(lines) * line_height + 4 + (2 * pad if callout else 0)
                result.append({"element": element, "h": height, "spans": spans,
                               "wrapped": lines, "callout": callout, "inset": inset})
        total = sum(item["h"] for item in result) + gap * max(0, len(result) - 1)
        return result, total

    def render_table(self, slide, item, y, line_height, pad):
        element = item["element"]
        shape = slide.shapes.add_table(len(element.rows), len(item["widths"]),
                                       Pt(LEFT), Pt(y), Pt(WIDTH), Pt(item["h"]))
        table = shape.table
        table.first_row = True
        table.horz_banding = False
        for ci, width in enumerate(item["widths"]):
            table.columns[ci].width = Pt(width)
        for ri, row in enumerate(element.rows):
            table.rows[ri].height = Pt(item["row_heights"][ri])
            for ci, source_cell in enumerate(row):
                cell = table.cell(ri, ci)
                cell.fill.solid()
                cell.fill.fore_color.rgb = rgb(NAVY if ri == 0 else ("F2F6F9" if ri % 2 else WHITE))
                cell.margin_left = cell.margin_right = Pt(pad)
                cell.margin_top = cell.margin_bottom = Pt(pad + 1.5)
                cell.vertical_anchor = MSO_ANCHOR.TOP
                set_text(cell.text_frame, item["wrapped"][ri][ci], BODY_SIZE,
                         line_height, WHITE if ri == 0 else INK)
                # set_text resets text-frame padding: table cell owns it via tcPr.
                cell.margin_left = cell.margin_right = Pt(pad)
                cell.margin_top = cell.margin_bottom = Pt(pad + 1.5)
                tcpr = cell._tc.get_or_add_tcPr()
                for side in ("lnL", "lnR", "lnT", "lnB"):
                    line = OxmlElement(f"a:{side}")
                    line.set("w", "6350")
                    fill = OxmlElement("a:solidFill")
                    color = OxmlElement("a:srgbClr")
                    color.set("val", WHITE if ri == 0 else RULE)
                    fill.append(color)
                    line.append(fill)
                    tcpr.append(line)
                self.expected.append(norm(plain(source_cell)))
                self.actual.append(norm(cell.text))
        return shape

    def cover(self, title, author, date, total):
        slide = self.new_slide(1, total)
        title_lines = wrap(title, 800, TITLE_SIZE)
        self.text(slide, title, LEFT, 174, 800, len(title_lines) * 37 + 8,
                  TITLE_SIZE, 37, NAVY, title_lines, audit=True)
        y = 174 + len(title_lines) * 37 + 32
        self.text(slide, author, LEFT, y, WIDTH, 30, BODY_SIZE, 25, TEAL, audit=True)
        self.text(slide, date, LEFT, y + 40, WIDTH, 30, BODY_SIZE, 25, MUTED, audit=True)
        self.receipts.append({"slide": 1, "title": plain(title), "cover": True})

    def content_slide(self, title, elements, number, total):
        slide = self.new_slide(number, total)
        title = [replace(s, bold=True) for s in title]
        title_lines = wrap(title, WIDTH, TITLE_SIZE)
        if len(title_lines) > 2:
            raise ValueError(f"Title exceeds two lines: {plain(title)}")
        title_h = len(title_lines) * 35 + 5
        self.text(slide, title, LEFT, 38, WIDTH, title_h, TITLE_SIZE, 35, NAVY,
                  lines=title_lines, audit=True)
        start = 38 + title_h + 18
        available = CONTENT_BOTTOM - start
        chosen = None
        for lh, gap, pad in ((25.5, 10, 8), (25, 8, 7), (24.5, 7, 6),
                              (24, 6, 5), (23.5, 5, 4), (23, 4, 3)):
            plan, height = self.plan(elements, lh, gap, pad)
            if height <= available:
                chosen = plan, height, lh, gap, pad
                break
        if chosen is None:
            raise ValueError(f"Slide {number} cannot fit at 20 pt: {height:.1f} > {available:.1f} pt")
        plan, height, lh, gap, pad = chosen
        # Sparse slides gain air between blocks without changing font sizes.
        if len(plan) > 1:
            gap = min(gap + 9, gap + max(0, available - height) / (len(plan) - 1))
        y, bounds = start, []
        for item in plan:
            if item["element"].kind == "table":
                shape = self.render_table(slide, item, y, lh, pad)
            elif item["callout"]:
                shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(LEFT), Pt(y), Pt(WIDTH), Pt(item["h"]))
                add_fill(shape, PALE)
                inset = item["inset"]
                self.text(slide, item["spans"], LEFT + inset, y + pad + 1,
                          WIDTH - 2 * inset, item["h"] - 2 * pad, BODY_SIZE, lh,
                          NAVY, item["wrapped"], audit=True)
            else:
                shape = self.text(slide, item["spans"], LEFT, y, WIDTH, item["h"],
                                  BODY_SIZE, lh, INK, item["wrapped"], audit=True)
            bounds.append({"kind": item["element"].kind, "top": round(y, 2),
                           "bottom": round(y + item["h"], 2),
                           "lines": len(item.get("wrapped", [])),
                           "rows": item.get("row_heights")})
            y += item["h"] + gap
        assert not bounds or bounds[-1]["bottom"] <= CONTENT_BOTTOM + .02
        self.receipts.append({"slide": number, "title": plain(title), "line_height_pt": lh,
                              "body_font_pt": BODY_SIZE, "elements": bounds,
                              "bottom_pt": round(y - gap, 2)})

    def save(self, output, source):
        if self.expected != self.actual:
            mismatches = [(i, a, b) for i, (a, b) in enumerate(zip(self.expected, self.actual)) if a != b]
            raise ValueError(f"Text coverage mismatch: {mismatches[:3]}")
        output.parent.mkdir(parents=True, exist_ok=True)
        temporary = output.with_name(output.stem + ".building.pptx")
        self.prs.save(temporary)
        check = Presentation(temporary)
        if len(check.slides) != 19:
            raise ValueError(f"Expected 19 slides, got {len(check.slides)}")
        for slide in check.slides:
            for shape in slide.shapes:
                if shape.left < 0 or shape.top < 0 or shape.left + shape.width > check.slide_width + 10:
                    raise ValueError("Shape outside slide width")
                if shape.top + shape.height > check.slide_height + 10:
                    raise ValueError("Shape outside slide height")
        temporary.replace(output)
        receipt = {"source": str(source), "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
                   "output": str(output), "slides": len(check.slides),
                   "tables": sum(shape.has_table for slide in check.slides for shape in slide.shapes),
                   "audited_text_units": len(self.expected), "font": "Arial",
                   "body_pt": BODY_SIZE, "title_pt": TITLE_SIZE,
                   "layout": self.receipts}
        return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--receipt", type=Path, default=Path("/private/tmp/astra-ct-pptx-layout.json"))
    args = parser.parse_args()
    before = hashlib.sha256(args.source.read_bytes()).digest()
    title, author, date, sections = read_source(args.source)
    if len(sections) != 18:
        raise ValueError(f"Expected 18 content headings + title, found {len(sections)}")
    builder = Builder()
    builder.cover(title, author, date, 19)
    for index, (heading, elements) in enumerate(sections, 2):
        builder.content_slide(heading, elements, index, 19)
    if hashlib.sha256(args.source.read_bytes()).digest() != before:
        raise ValueError("Source changed during build; rerun against the frozen input")
    receipt = builder.save(args.output, args.source)
    args.receipt.write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps({key: value for key, value in receipt.items() if key != "layout"},
                     ensure_ascii=False, indent=2))
    for item in receipt["layout"][1:]:
        print(f"slide {item['slide']:02d}: bottom={item['bottom_pt']:.1f}pt; line={item['line_height_pt']}pt")
    print(f"Layout receipt: {args.receipt}")


if __name__ == "__main__":
    main()
