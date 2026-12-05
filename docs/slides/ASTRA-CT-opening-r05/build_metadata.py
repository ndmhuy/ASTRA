#!/usr/bin/env python3
"""Build a native three-slide ASTRA metadata opening/close from supplied evidence.

Run: /private/tmp/astra-ct-pptx-venv/bin/python build_metadata.py
No source deck or shared presentation is modified.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

from lxml import etree as ET
from pptx import Presentation
from pptx.util import Inches, Pt
from PIL import Image

import template_helpers as h

HERE = Path(__file__).resolve().parent
SOURCE = Path('/Users/huynguyen/Downloads/ASTRA_Final_Classroom_EN (1).pptx')
SOURCE_SHA256 = 'ac5b5c132b2058c7cfe216dd60f00b8bba85fb5bebf6669c80f443041168e66e'
ROSTER = [
    ('Nguyễn Đình Minh Huy', '25125083'),
    ('Nguyễn Đăng Khang', '25125017'),
    ('Nguyễn Phú Trọng', '25125067'),
    ('Châu Tấn Phát', '25125061'),
    ('Lê Trần Hoàng Long', '25125087'),
    ('Trần Ngọc Tuấn Anh', '25125004'),
    ('Lê Quỳnh Anh', '25125071'),
]


def source_metadata(source):
    data = source.read_bytes()
    if hashlib.sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError('Updated evidence file changed; recheck metadata before rebuilding.')
    prs = Presentation(source)
    cover = [r.text for s in prs.slides[0].shapes if s.has_text_frame
             for p in s.text_frame.paragraphs for r in p.runs]
    if 'ASTRA' not in cover or not any('CS252' in t for t in cover):
        raise ValueError('Expected product/course metadata absent from source cover.')
    if not any('GROUP 1' in t and 'TRIAL AND SUCCESS' in t for t in cover):
        raise ValueError('Expected source team label absent.')
    roster_slide = prs.slides[21]
    texts = [r.text for s in roster_slide.shapes if s.has_text_frame
             for p in s.text_frame.paragraphs for r in p.runs]
    actual = [(texts[i-1], t) for i,t in enumerate(texts) if re.fullmatch(r'\d{8}',t)]
    if actual != ROSTER:
        raise ValueError(f'Supplied roster differs from the pinned seven pairs: {actual}')
    return data, actual


def attribution(logical_slide, part, role):
    return (
        f'{role}. Metadata transcribed from the supplied updated ASTRA deck: {SOURCE}; '
        f'logical slide {logical_slide}, package part {part}. '
        f'Source SHA-256: {SOURCE_SHA256}. '
        'Template: /Users/huynguyen/Downloads/astra-ct-template.pptx. '
        'Proper names and student IDs are reproduced exactly as supplied. '
        'This metadata slide makes no generation, verification, usability, or benchmark claim. '
        'The source evidence deck is not the narrative baseline; root integrates these two bookends.'
    )


def screenshot_attribution():
    return (
        'The paired Request → Receive example uses the THPT Mathematics 22-question, '
        '90-minute demo case in the supplied updated ASTRA evidence deck. The image is '
        'the original embedded screenshot: logical slide 7, package part '
        'ppt/media/image-4-1.png; SHA-256 '
        '195b7e6844bd18316535f539ed8f04413f187b3754577474d4def2beeabad325. '
        f'Deck SHA-256: {SOURCE_SHA256}. '
        'The deck notes identify the paper as a prepared local demo fixture; no model '
        'call created the capture. It shows a partial paper preview, not a recorded '
        'request-to-model run, completed key, or approval.'
    )


def refresh_package_summary(path):
    with ZipFile(path) as z:
        info = z.infolist(); parts = {i.filename:z.read(i.filename) for i in info}
    root = ET.fromstring(parts['docProps/app.xml'])
    ns = '{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}'
    for name,value in [('Slides','3'),('Notes','3'),('HiddenSlides','0'),('Company','')]:
        item = root.find(ns+name)
        if item is None:
            item = ET.SubElement(root,ns+name)
        item.text = value
    parts['docProps/app.xml'] = ET.tostring(root,encoding='UTF-8',xml_declaration=True,standalone=True)
    temp = path.with_name(path.name+'.tmp')
    with ZipFile(temp,'w',ZIP_DEFLATED) as z:
        for item in info:
            z.writestr(item,parts[item.filename])
    os.replace(temp,path)


def build(source=SOURCE, output=HERE/'metadata-fragment.pptx', screenshot=None):
    source, output = Path(source), Path(output)
    screenshot = Path(screenshot) if screenshot else HERE.parent/'ASTRA-CT-revision-inputs/evidence-assets/new-slide04-image-4-1.png'
    original, roster = source_metadata(source)
    expected_image_sha256 = '195b7e6844bd18316535f539ed8f04413f187b3754577474d4def2beeabad325'
    if hashlib.sha256(screenshot.read_bytes()).hexdigest() != expected_image_sha256:
        raise ValueError('Prepared-demo screenshot differs from the pinned native source asset.')
    prs = h.new_presentation()
    prs.core_properties.title = 'ASTRA · CS252 Computational Thinking — Metadata'
    prs.core_properties.subject = 'Cover, problem/example and exact supplied Group 1 team roster'
    prs.core_properties.author = 'Group 1 · Trial and Success'
    prs.core_properties.last_modified_by = 'Group 1 · Trial and Success'

    cover = prs.slides.add_slide(h.get_layout(prs,'COVER'))
    h.add_text(cover,'ASTRA',.6,1.45,12.13,1.22,size=58,bold=True,font=h.TITLE_FONT,name='ASTRA cover title')
    h.add_text(cover,'CS252 Computational Thinking',.6,3.03,12.13,.60,size=28,font=h.TITLE_FONT,name='ASTRA course')
    h.add_text(cover,'Group 1 · Trial and Success',.6,4.05,12.13,.55,size=24,color=h.MUTED,name='ASTRA team')
    # Four restrained rule segments reuse the template's pillar palette.
    for i,key in enumerate(['decomposition','pattern','abstraction','algorithm']):
        h.add_shape(cover,.6+i*3.035,5.22,2.735,.075,h.pillar_style(key)['mid'],None)
    h.add_notes(cover,attribution(1,'ppt/slides/slide1.xml','Opening metadata cover'))

    example = h.add_slide(
        prs,
        'From an exam brief to a reviewable paper',
        'Exam authors need accurate, well-structured assessments. Writing and checking take time, and AI can still make mistakes.',
        pillar='problem', level='L1', slide_number='A.I',
        takeaway='ASTRA turns a request into a structured draft for the user to inspect.',
        transition='Next: define the complete inputs, outputs and constraints.',
        notes=(
            'Human-language problem and paired illustrative Request → Receive example. '
            'Request: “Create a medium-difficulty THPT Mathematics exam with 22 questions and a 90-minute duration.” '
            'Receive: a structured draft paper for review. The screenshot is a prepared Mathematics fixture, '
            'not a recorded output of the example request or a live model result. '
            + screenshot_attribution()
        ))
    h.add_panel(
        example, 'THE NEED',
        'Exam authors must balance scope, question structure, answer quality and clear explanations. '
        'A draft needs review before the user decides whether to approve it.',
        .6, 2.02, 5.45, 1.38, pillar='problem', body_size=16)
    h.add_panel(
        example, 'REQUEST',
        '“Create a medium-difficulty THPT Mathematics exam with 22 questions and a 90-minute duration.”',
        .6, 3.62, 5.45, 1.12, pillar='neutral', body_size=16)
    h.add_panel(
        example, 'RECEIVE',
        'A structured draft paper for the user to inspect.',
        .6, 4.96, 5.45, 1.0, pillar='neutral', body_size=16)
    with Image.open(screenshot) as im:
        image_width, image_height = im.size
    picture_width = 6.18
    picture_height = picture_width * image_height / image_width
    example.shapes.add_picture(str(screenshot), Inches(6.50), Inches(2.02),
                               width=Inches(picture_width), height=Inches(picture_height))
    h.add_text(
        example,
        'Prepared ASTRA demo fixture · mathematics paper preview · illustrative, not a live generation result',
        6.50, 5.35, 6.18, .46, size=12, color=h.MUTED, name='Prepared demo caption')

    closing = prs.slides.add_slide(h.get_layout(prs,'NEUTRAL'))
    h.add_text(closing,'Group 1 · Trial and Success',.6,.5,12.13,1.1,size=30,bold=True,font=h.TITLE_FONT,name='ASTRA roster title')
    h.add_text(closing,'ASTRA · CS252 Computational Thinking',.6,1.43,12.13,.45,size=16,color=h.MUTED,name='ASTRA roster description')
    table = h.add_table(closing,['Team member','Student ID'],roster,.6,2.02,12.13,4.15,
                        pillar='neutral',widths=[9.0,3.13],size=20,header_size=16)
    for row in table.rows:
        for cell in row.cells:
            cell.margin_top = cell.margin_bottom = Inches(.06)
            for paragraph in cell.text_frame.paragraphs:
                paragraph.space_after = Pt(0)
    h.add_text(closing,'Thank you',.6,6.38,12.13,.45,size=20,bold=True,font=h.TITLE_FONT,name='ASTRA closing')
    h.add_notes(closing,attribution(22,'ppt/slides/slide19.xml','Closing team roster'))
    h.save(prs,output)
    refresh_package_summary(output)
    if source.read_bytes() != original:
        raise ValueError('Source changed during build.')

    # Read the actual saved fragment, not only the in-memory authoring objects.
    check = Presentation(output)
    if len(check.slides) != 3:
        raise ValueError('Metadata fragment must contain exactly three slides.')
    table = next(s.table for s in check.slides[2].shapes if s.has_table)
    observed = [(table.cell(i,0).text,table.cell(i,1).text) for i in range(1,8)]
    if observed != ROSTER:
        raise ValueError('Saved roster differs from the supplied roster.')
    for i,slide in enumerate(check.slides):
        note = slide.notes_slide.notes_text_frame.text if slide.has_notes_slide else ''
        if not note or SOURCE_SHA256 not in note:
            raise ValueError('Saved metadata attribution missing.')
        if i == 1 and (expected_image_sha256 not in note or 'prepared local demo fixture' not in note):
            raise ValueError('Prepared-demo screenshot provenance is missing.')
    issues = h.check_bounds(check)
    if issues:
        raise ValueError(f'Metadata geometry exceeds slide bounds: {issues}')
    result = {'output':str(output),'sha256':hashlib.sha256(output.read_bytes()).hexdigest(),
              'slides':3,'roster_pairs':7,'source_sha256':SOURCE_SHA256,
              'screenshot_sha256':expected_image_sha256,
              'source_unchanged':True,'native_table':True,'pictures':sum(s.shape_type==13 for slide in check.slides for s in slide.shapes),
              'notes_attribution_on_all_slides':True,'bounds_issues':issues,
              'render_status':'Native readback verified; rendered review belongs to root.'}
    receipt = output.with_suffix('.receipt.json')
    receipt.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(result,indent=2,ensure_ascii=False))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=SOURCE)
    parser.add_argument('--output',type=Path,default=HERE/'metadata-fragment.pptx')
    parser.add_argument('--screenshot',type=Path)
    args = parser.parse_args()
    build(args.source,args.output,args.screenshot)
