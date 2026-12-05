#!/usr/bin/env python3
"""Apply the supplied ASTRA template without reconstructing existing slides.

Uses ZIP/OOXML to preserve shapes, notes, media, charts, relationships and text.
The template master/layout/theme graph is imported under ppt/r05Template/.
Content-only variants avoid duplicating a slide's existing native frame.
Run with /private/tmp/astra-ct-pptx-venv/bin/python.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import posixpath
import re
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

NS = {'a': 'http://schemas.openxmlformats.org/drawingml/2006/main',
      'p': 'http://schemas.openxmlformats.org/presentationml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
RELNS = 'http://schemas.openxmlformats.org/package/2006/relationships'
CTNS = 'http://schemas.openxmlformats.org/package/2006/content-types'
LAYOUT_TYPE = NS['r'] + '/slideLayout'
MASTER_TYPE = NS['r'] + '/slideMaster'
TEMPLATE = Path('/Users/huynguyen/Downloads/astra-ct-template.pptx')
DEFAULT_SOURCE = Path(__file__).resolve().parent.parent / 'ASTRA-CT-working/R03-pending.pptx'
DEFAULT_OUTPUT = Path(__file__).resolve().parent / 'template-pilot/R03-template-adapted.pptx'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def xml(data):
    return ET.fromstring(data)


def dump(root):
    return ET.tostring(root, encoding='UTF-8', xml_declaration=True, standalone=True)


def rels_name(part):
    return posixpath.join(posixpath.dirname(part), '_rels', posixpath.basename(part) + '.rels')


def resolve(part, target):
    return target.lstrip('/') if target.startswith('/') else posixpath.normpath(posixpath.join(posixpath.dirname(part), target))


def ordered_slides(parts):
    relationships = {x.get('Id'): x.get('Target') for x in xml(parts['ppt/_rels/presentation.xml.rels'])}
    return [resolve('ppt/presentation.xml', relationships[x.get('{'+NS['r']+'}id')])
            for x in xml(parts['ppt/presentation.xml']).findall('p:sldIdLst/p:sldId', NS)]


def text_runs(data):
    return xml(data).xpath('//a:t/text()', namespaces=NS)


def structure_signature(data):
    root = xml(data)
    return {
        'shape_ids': root.xpath('//p:cNvPr/@id', namespaces=NS),
        'transforms': [ET.tostring(e) for e in root.xpath('//a:xfrm', namespaces=NS)],
        'kinds': [e.tag for e in root.find('p:cSld/p:spTree', NS)],
        'pictures': root.xpath('count(//p:pic)', namespaces=NS),
        'tables': root.xpath('count(//a:tbl)', namespaces=NS),
        'charts': len(root.xpath('//*[local-name()="chart"]')),
    }


def pillar_for(data):
    root = xml(data)
    top = []
    for shape in root.findall('p:cSld/p:spTree/p:sp', NS):
        off = shape.find('p:spPr/a:xfrm/a:off', NS)
        if off is not None and int(off.get('y', '0')) < 1005840:
            top.extend(shape.xpath('.//a:t/text()', namespaces=NS))
    label = ' '.join(top).upper()
    for needle, layout in [('PROBLEM DEFINITION', 'PILLAR_PROBLEM'),
                           ('DECOMPOSITION', 'PILLAR_DECOMP'),
                           ('PATTERN RECOGNITION', 'PILLAR_PATTERN'),
                           ('ABSTRACTION', 'PILLAR_ABSTRACT'),
                           ('ALGORITHMIC DESIGN', 'PILLAR_ALGO')]:
        if needle in label:
            return layout
    return 'NEUTRAL'


def normalize_fonts(data):
    root = xml(data)
    changes = 0
    for node in root.findall('.//a:latin', NS):
        if node.get('typeface') in {'Arial', 'Aptos', 'Aptos Display'}:
            node.set('typeface', 'Calibri'); changes += 1
    # The first large text shape at the template title position is the title.
    for shape in root.findall('p:cSld/p:spTree/p:sp', NS):
        off = shape.find('p:spPr/a:xfrm/a:off', NS)
        ext = shape.find('p:spPr/a:xfrm/a:ext', NS)
        if off is None or ext is None or not shape.findall('.//a:t', NS):
            continue
        if int(off.get('y')) < 1005840 and int(ext.get('cx')) > 3657600:
            for props in shape.findall('.//a:rPr', NS):
                node = props.find('a:latin', NS)
                if node is None:
                    node = ET.SubElement(props, '{'+NS['a']+'}latin')
                if node.get('typeface') != 'Cambria':
                    node.set('typeface', 'Cambria'); changes += 1
            break
    return (dump(root), changes) if changes else (data, 0)


def apply_template(source, output, template=TEMPLATE, preserve_slide_xml=False, expected_source_sha256=None):
    source, output, template = Path(source).resolve(), Path(output).resolve(), Path(template).resolve()
    if output in {source, template}:
        raise ValueError('Output must be a separate owned file.')
    source_bytes, template_bytes = source.read_bytes(), template.read_bytes()
    if expected_source_sha256 and sha(source_bytes) != expected_source_sha256:
        raise ValueError('Source hash differs from the expected collaborator snapshot.')
    with ZipFile(source) as z:
        info = {x.filename: x for x in z.infolist()}
        original = {x.filename: z.read(x.filename) for x in z.infolist()}
    with ZipFile(template) as z:
        incoming = {x.filename: z.read(x.filename) for x in z.infolist()}
    parts = dict(original)
    if any(name.startswith('ppt/r05Template/') for name in original):
        raise ValueError('Source already contains r05 template parts; refusing a duplicate import.')
    src_size = xml(parts['ppt/presentation.xml']).find('p:sldSz', NS)
    tpl_size = xml(incoming['ppt/presentation.xml']).find('p:sldSz', NS)
    if (src_size.get('cx'), src_size.get('cy')) != (tpl_size.get('cx'), tpl_size.get('cy')):
        raise ValueError('Slide sizes differ; no implicit scaling is allowed.')
    tpres = xml(incoming['ppt/presentation.xml'])
    tprels = {r.get('Id'): r.get('Target') for r in xml(incoming['ppt/_rels/presentation.xml.rels'])}
    first_master = tpres.find('p:sldMasterIdLst/p:sldMasterId', NS)
    master_part = resolve('ppt/presentation.xml', tprels[first_master.get('{'+NS['r']+'}id')])
    imported = {}

    def import_part(name):
        if name in imported:
            return imported[name]
        if name not in incoming:
            raise ValueError('Template dependency missing: '+name)
        new = 'ppt/r05Template/'+name.removeprefix('ppt/')
        imported[name] = new
        parts[new] = incoming[name]
        rp = rels_name(name)
        if rp in incoming:
            relationships = xml(incoming[rp])
            for r in relationships:
                if r.get('TargetMode') == 'External':
                    continue
                dest = import_part(resolve(name, r.get('Target')))
                r.set('Target', posixpath.relpath(dest, posixpath.dirname(new)))
            parts[rels_name(new)] = dump(relationships)
        return new

    new_master = import_part(master_part)
    ct = xml(parts['[Content_Types].xml'])
    template_ct = xml(incoming['[Content_Types].xml'])
    content_types = {x.get('PartName').lstrip('/'): x.get('ContentType') for x in template_ct if x.tag.endswith('Override')}
    existing_overrides = {x.get('PartName') for x in ct if x.tag.endswith('Override')}

    def add_override(name, content_type):
        if '/'+name not in existing_overrides:
            ET.SubElement(ct, '{'+CTNS+'}Override', PartName='/'+name, ContentType=content_type)
            existing_overrides.add('/'+name)

    for old, new in imported.items():
        if old in content_types:
            add_override(new, content_types[old])
    defaults = {x.get('Extension') for x in ct if x.tag.endswith('Default')}
    for item in template_ct:
        if item.tag.endswith('Default') and item.get('Extension') not in defaults:
            ct.append(copy.deepcopy(item)); defaults.add(item.get('Extension'))

    # Native slide frames already carry the same template palette and glyphs.
    # Keep them. Blank inherited decorations prevent doubled titles/footer/tags.
    variants = {}
    master = xml(parts[new_master])
    mrels = xml(parts[rels_name(new_master)])
    mids = master.find('p:sldLayoutIdLst', NS)
    next_id = max([int(x.get('id')) for x in mids]+[2147483648])+1
    for old, new in list(imported.items()):
        if '/slideLayouts/' not in old or not old.endswith('.xml'):
            continue
        layout = xml(parts[new]); cs = layout.find('p:cSld', NS)
        name = cs.get('name')
        if name not in {'NEUTRAL','PILLAR_PROBLEM','PILLAR_DECOMP','PILLAR_PATTERN','PILLAR_ABSTRACT','PILLAR_ALGO'}:
            continue
        variant = new.replace('.xml', '-content-only.xml')
        cs.set('name', 'R05 content-only '+name)
        tree = cs.find('p:spTree', NS)
        for child in list(tree):
            if child.tag not in {'{'+NS['p']+'}nvGrpSpPr','{'+NS['p']+'}grpSpPr'}:
                tree.remove(child)
        parts[variant] = dump(layout)
        parts[rels_name(variant)] = parts[rels_name(new)]
        add_override(variant, content_types[old])
        rid = 'rIdR05Content'+str(len(variants)+1)
        ET.SubElement(mrels, '{'+RELNS+'}Relationship', Id=rid, Type=LAYOUT_TYPE,
                      Target=posixpath.relpath(variant, posixpath.dirname(new_master)))
        ET.SubElement(mids, '{'+NS['p']+'}sldLayoutId', id=str(next_id), attrib={'{'+NS['r']+'}id':rid})
        next_id += 1; variants[name] = variant
    parts[new_master], parts[rels_name(new_master)] = dump(master), dump(mrels)
    pres, prels = xml(parts['ppt/presentation.xml']), xml(parts['ppt/_rels/presentation.xml.rels'])
    rid = 'rIdR05TemplateMaster'
    if any(r.get('Id') == rid for r in prels):
        raise ValueError('Template master relationship already exists.')
    ET.SubElement(prels, '{'+RELNS+'}Relationship', Id=rid, Type=MASTER_TYPE,
                  Target=posixpath.relpath(new_master, 'ppt'))
    ml = pres.find('p:sldMasterIdLst', NS)
    mid = max([int(x.get('id')) for x in ml]+[2147483648])+1
    ET.SubElement(ml, '{'+NS['p']+'}sldMasterId', id=str(mid), attrib={'{'+NS['r']+'}id':rid})
    slides = ordered_slides(original)
    slide_report = []
    for i, part in enumerate(slides, 1):
        layout = pillar_for(parts[part]); relationships = xml(parts[rels_name(part)])
        lr = next(r for r in relationships if r.get('Type') == LAYOUT_TYPE)
        old_target = lr.get('Target')
        lr.set('Target', posixpath.relpath(variants[layout], posixpath.dirname(part)))
        parts[rels_name(part)] = dump(relationships)
        changes = 0
        if not preserve_slide_xml:
            parts[part], changes = normalize_fonts(parts[part])
        if text_runs(parts[part]) != text_runs(original[part]):
            raise ValueError('Visible text changed: '+part)
        if structure_signature(parts[part]) != structure_signature(original[part]):
            raise ValueError('Native shape structure/geometry changed: '+part)
        slide_report.append({'slide':i,'part':part,'layout':layout,'old_layout_target':old_target,'font_properties_changed':changes})
    parts['ppt/presentation.xml'], parts['ppt/_rels/presentation.xml.rels'] = dump(pres), dump(prels)
    parts['[Content_Types].xml'] = dump(ct)
    notes = [n for n in original if n.startswith('ppt/notesSlides/') or n.startswith('ppt/notesMasters/')]
    protected = [n for n in original if n.startswith(('ppt/media/','ppt/charts/','ppt/embeddings/','ppt/comments/'))]
    for name in notes+protected:
        if parts[name] != original[name]:
            raise ValueError('Protected part changed: '+name)
    # Check every internal relationship in the final package before writing.
    for name, data in parts.items():
        if name.endswith('.rels'):
            source_part = posixpath.join(posixpath.dirname(posixpath.dirname(name)), posixpath.basename(name)[:-5]) if name != '_rels/.rels' else ''
            for r in xml(data):
                if r.get('TargetMode') != 'External' and resolve(source_part, r.get('Target')) not in parts:
                    raise ValueError('Dangling relationship: '+name+' -> '+r.get('Target'))
    if source.read_bytes() != source_bytes or template.read_bytes() != template_bytes:
        raise ValueError('Input changed concurrently; output not saved.')
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name+'.tmp')
    with ZipFile(temp, 'w', ZIP_DEFLATED) as z:
        for name, data in parts.items():
            z.writestr(info[name] if name in info else name, data)
    os.replace(temp, output)
    # Reopen the actual written artifact; do not rely only on in-memory checks.
    with ZipFile(output) as z:
        if z.testzip() is not None:
            raise ValueError('Output ZIP integrity check failed.')
        for name in notes+protected:
            if z.read(name) != original[name]:
                raise ValueError('Written protected part mismatch: '+name)
        for part in slides:
            if text_runs(z.read(part)) != text_runs(original[part]):
                raise ValueError('Written text mismatch: '+part)
    receipt = {'source':str(source),'source_sha256':sha(source_bytes),
               'template':str(template),'template_sha256':sha(template_bytes),
               'output':str(output),'output_sha256':sha(output.read_bytes()),
               'slide_count':len(slides),'all_slide_text_preserved':True,
               'all_shape_ids_types_and_geometry_preserved':True,
               'notes_parts_byte_identical':len(notes),'protected_media_chart_comment_parts_byte_identical':len(protected),
               'source_parts_removed':[],'imported_template_dependency_parts':len(imported),
               'content_only_adapter_layouts':len(variants),'internal_relationships_resolve':True,
               'slides':slide_report,
               'scope':'Template adaptation only. No narrative, metadata, benchmark claim, or note was replaced. Visual rendering remains a separate check.'}
    receipt_path = output.with_suffix('.receipt.json')
    receipt_path.write_text(json.dumps(receipt, indent=2)+'\n')
    return receipt


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--template', type=Path, default=TEMPLATE)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--preserve-slide-xml', action='store_true')
    parser.add_argument('--expected-source-sha256')
    args = parser.parse_args()
    result = apply_template(args.source,args.output,args.template,args.preserve_slide_xml,args.expected_source_sha256)
    print(json.dumps({k:v for k,v in result.items() if k != 'slides'},indent=2))


if __name__ == '__main__':
    main()
