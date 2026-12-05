#!/usr/bin/env python3
"""Build the frozen six-slide ASTRA evaluation fragment.

Latest WRITING-CONTRACT override: one readable message per slide.
Run with /private/tmp/astra-ct-pptx-venv/bin/python. Local owned outputs only.
Detailed prior wording, exact sources and qualifications live in
evaluation-notes-source.json and are included in every saved slide's notes.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_DATA_LABEL_POSITION, XL_TICK_MARK, XL_LEGEND_POSITION
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "ASTRA-CT-opening-r05"))
import template_helpers as h

P = h.pillar_style("algorithm")
SOURCE = HERE / "evaluation-notes-source.json"

def words(s, value, x, y, w, height=.48, size=22, bold=False, color=h.INK, align="left"):
    return h.add_text(s, value, x, y, w, height, size, bold, color, align=align)

def begin(prs, source, title, subtitle):
    # Use the actual supplied template, without extra locator/legend/footer boxes.
    slide = prs.slides.add_slide(h.get_layout(prs, P["layout"]))
    title_shape = slide.shapes.title
    if title_shape is not None:
        title_shape.text = title
        title_shape.left, title_shape.top = Inches(.6), Inches(.5)
        title_shape.width, title_shape.height = Inches(9.5), Inches(1.1)
        for paragraph in title_shape.text_frame.paragraphs:
            for run in paragraph.runs:
                run.font.name = h.TITLE_FONT
                run.font.size = Pt(30)
                run.font.bold = True
                run.font.color.rgb = h.rgb(h.INK)
    else:
        h.add_text(slide, title, .6, .5, 9.5, 1.1, 30, True, h.INK, h.TITLE_FONT)
    words(slide, subtitle, .6, 1.52, 12.13, .48, 19, color=h.MUTED)
    notes = source["notes"] + "\n\nPREVIOUS DETAILED VISIBLE CONTENT (retained in notes under the simplification override):\n"
    notes += source["previous_visible_content"]
    notes += "\n\nCURRENT SLIDE: " + title + "\nVisible scope: " + subtitle
    h.add_notes(slide, notes)
    return slide

def scope(slide, text):
    words(slide, text, .6, 5.88, 12.13, .60, 18, color=h.MUTED)

def bar(slide, labels, values, maximum, x=.6, y=2.25, w=12.1, height=3.30, seconds=False):
    data = CategoryChartData()
    data.categories = labels
    data.add_series("Reported result", values)
    shape = slide.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(x), Inches(y), Inches(w), Inches(height), data)
    shape.name = "Editable result chart"
    chart = shape.chart
    chart.has_legend = False
    plot = chart.plots[0]
    plot.gap_width = 85
    series = plot.series[0]
    series.format.fill.solid()
    series.format.fill.fore_color.rgb = h.rgb(P["mid"])
    series.format.line.fill.background()
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
    dl.show_value = True
    dl.number_format = '0.0" s"' if seconds else '0"/66"'
    dl.font.name, dl.font.size = h.BODY_FONT, Pt(23)
    dl.font.bold = True
    dl.font.color.rgb = h.rgb(P["dark"])
    style_axes(chart, maximum, 50 if seconds else 22)
    return chart

def style_axes(chart, maximum, major):
    value = chart.value_axis
    value.minimum_scale, value.maximum_scale, value.major_unit = 0, maximum, major
    value.major_tick_mark = value.minor_tick_mark = XL_TICK_MARK.NONE
    value.has_major_gridlines = True
    value.major_gridlines.format.line.color.rgb = h.rgb("E2E8F0")
    value.major_gridlines.format.line.width = Pt(.6)
    value.tick_labels.font.name, value.tick_labels.font.size = h.BODY_FONT, Pt(16)
    value.tick_labels.font.color.rgb = h.rgb(h.MUTED)
    value.tick_labels.number_format = "0"
    value.format.line.fill.background()
    category = chart.category_axis
    category.major_tick_mark = category.minor_tick_mark = XL_TICK_MARK.NONE
    category.tick_labels.font.name, category.tick_labels.font.size = h.BODY_FONT, Pt(22)
    category.tick_labels.font.color.rgb = h.rgb(h.INK)
    category.format.line.fill.background()

def repair_chart(slide):
    data = CategoryChartData()
    data.categories = ["Old loop (v1)", "Targeted repair (v2)"]
    data.add_series("Before", [58,55])
    data.add_series("After", [52,65])
    frame = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(.6), Inches(2.20), Inches(12.10), Inches(3.34), data)
    frame.name = "Editable sequential before-after chart"
    chart = frame.chart
    chart.has_legend = True
    chart.legend.position = XL_LEGEND_POSITION.BOTTOM
    chart.legend.include_in_layout = True
    chart.legend.font.name, chart.legend.font.size = h.BODY_FONT, Pt(20)
    plot = chart.plots[0]
    plot.gap_width, plot.overlap = 100, -10
    plot.has_data_labels = True
    plot.data_labels.position = XL_DATA_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.show_value = True
    plot.data_labels.number_format = "0"
    plot.data_labels.font.name, plot.data_labels.font.size = h.BODY_FONT, Pt(22)
    plot.data_labels.font.bold = True
    plot.data_labels.font.color.rgb = h.rgb(h.INK)
    for series,color in zip(plot.series,["94A3B8",P["mid"]]):
        series.format.fill.solid()
        series.format.fill.fore_color.rgb = h.rgb(color)
        series.format.line.fill.background()
    style_axes(chart,78,22)
    return chart

def build(output):
    sources = json.loads(SOURCE.read_text(encoding="utf-8"))["slides"]
    prs = h.new_presentation()
    titles = []

    title = "Judge usability before efficiency"
    s = begin(prs, sources[0], title, "Project priorities: quality first, then efficiency.")
    titles.append(title)
    for i,(n,label,rule) in enumerate([
        ("0","Usable file","Format + PDF: 3/3"),
        ("1","Correct keys","Target ≥95%; zero regressions"),
        ("2","Useful checks","Catch errors; few false alarms"),
        ("3","Efficient runs","Compare time, tokens and cost"),
    ]):
        y = 2.25 + i*.79
        words(s,n,.65,y,.60,.53,29,True,P["mid"])
        words(s,label,1.52,y,3.02,.53,26,True,P["dark"])
        words(s,rule,4.70,y+.03,7.98,.53,24)
    scope(s,"Selection criteria · accuracy and regression goals are targets, not guarantees.")

    title = "Separate checking improved the recorded result"
    s = begin(prs, sources[1], title, "Historical Haiku 5.5 · reported correct questions.")
    titles.append(title)
    bar(s,["One-shot","Separated roles"],[50,58],78)
    scope(s,"3 × 22 calculus questions per arm · combined architecture changes, not a context-only test.")

    title = "Targeted repair reversed the reported decline"
    s = begin(prs, sources[2], title, "Haiku 5.5 · sequential runs · correct questions out of 66.")
    titles.append(title)
    repair_chart(s)
    scope(s,"Historical and v2 contracts differ · zero observed regressions across the six v2 paper runs.")

    title = "Zero false alarms still left a silent error"
    s = begin(prs, sources[3], title, "Haiku 5.5 · v2 parallel + repair · 3 × 22 calculus questions.")
    titles.append(title)
    for x,num,label,color in [
        (.60,"65/66","correct",P["dark"]),
        (4.75,"0","false alarms",P["dark"]),
        (8.90,"1","missed error","881337"),
    ]:
        words(s,num,x,2.61,3.85,1.06,54,True,color,"center")
        words(s,label,x,3.92,3.85,.57,27,True,color,"center")
    words(s,"0 FP does not mean 0 errors.",.60,5.12,12.13,.61,25,True,h.INK,"center")
    scope(s,"Reported outcome: 65 correct items; no correct item flagged; the one wrong item received no warning.")

    title = "Parallel reduced whole-paper waiting time"
    s = begin(prs, sources[4], title, "Time through PDF · Haiku 5.5 v2 · both final arms: 65/66 correct.")
    titles.append(title)
    bar(s,["Sequence","Parallel"],[223.8,186.2],285,x=.6,y=2.25,w=9.16,height=3.30,seconds=True)
    words(s,"16.8%",9.84,3.00,2.89,.88,42,True,P["dark"],"center")
    words(s,"less time",9.84,3.99,2.89,.50,24,True,P["dark"],"center")
    scope(s,"3 papers per arm · configuration comparison: Sequence already overlaps Solver · throughput unmeasured.")

    title = "These suites cannot rank the models fairly"
    s = begin(prs, sources[5], title, "Different work is measured; there is no matched Opus v2 arm.")
    titles.append(title)
    for x,title2,boundary,numbers,condition,color in [
        (.60,"Haiku 5.5","Full paper → PDF","65/66 · 186.2 s","Suite B · v2 parallel + repair",P["dark"]),
        (7.00,"Opus 5.5 medium","Starts after Composer","53/66 fixed · 84.1 s","Suite A · frozen drafts · supplied only",h.INK),
    ]:
        words(s,title2,x,2.29,5.71,.57,29,True,color)
        words(s,boundary,x,3.12,5.71,.51,24,True,color)
        words(s,numbers,x,3.94,5.71,.65,30,True,color)
        words(s,condition,x,4.83,5.71,.48,18,color=h.MUTED)
    scope(s,"Three papers / drafts per arm · retain the Haiku candidate; no model, effort or cash-cost winner is proved.")

    h.save(prs,output)
    actual = Presentation(str(output))
    source_rows=[]
    for index,(slide,entry,title) in enumerate(zip(actual.slides,sources,titles),1):
        if "SOURCE ROWS:" not in slide.notes_slide.notes_text_frame.text:
            raise RuntimeError(f"Missing source notes on slide {index}")
        if title not in [s.text for s in slide.shapes if s.has_text_frame]:
            raise RuntimeError(f"Missing title on slide {index}")
        source_rows.append({"id":f"E{index}","title":title,"sources":entry["sources"],
            "native_charts":sum(bool(s.has_chart) for s in slide.shapes),
            "native_tables":sum(bool(s.has_table) for s in slide.shapes),
            "notes_characters":len(slide.notes_slide.notes_text_frame.text)})
    receipt={
        "status":"FROZEN_FOR_IMMEDIATE_INTEGRATION; structural read-back passed; visual rendering not verified",
        "output":str(output),
        "sha256":hashlib.sha256(output.read_bytes()).hexdigest(),
        "slide_count":len(actual.slides),
        "native_chart_count":sum(s["native_charts"] for s in source_rows),
        "native_table_count":sum(s["native_tables"] for s in source_rows),
        "bounds_issues":h.check_bounds(actual),
        "source_report_commit":"e1d7af28c484116124a9e56282f30056df086212",
        "source_runtime_commit":"3cd28cd9bfcc3d5ab4294601ddc1ad041038c7b4",
        "supplied_docx_sha256":"dcef4b5dc0e4ef365f4f7b185a82f9a9cb0a215307fe9d6e8c6884cfbb38926b",
        "notes_source_sha256":hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "template":str(h.TEMPLATE),
        "template_sha256":hashlib.sha256(h.TEMPLATE.read_bytes()).hexdigest(),
        "slides":source_rows,
        "no_new_provider_calls":True,
        "no_drive_writes":True,
        "visual_render":"Not rerun: prior LibreOffice conversion exited134; integration is not gated on review",
    }
    if receipt["slide_count"]!=6 or receipt["native_chart_count"]!=3 or receipt["bounds_issues"]:
        raise RuntimeError("Fragment structure failed")
    (HERE/"evaluation-fragment.receipt.json").write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({k:receipt[k] for k in ("status","output","sha256","slide_count","native_chart_count","native_table_count","bounds_issues")},indent=2))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--output",type=Path,default=HERE/"evaluation-fragment.pptx")
    args=parser.parse_args()
    output=args.output.resolve()
    if output.parent!=HERE.resolve():
        parser.error("Output must remain in the owned pipeline-development directory")
    build(output)
