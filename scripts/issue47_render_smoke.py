"""Render synthetic issue #47 layout fixtures; no provider, approval or publication.

Run with an offline compiler (MiKTeX must have its installer disabled):
python -m scripts.issue47_render_smoke --output runs/issue47-layout --compiler PATH
"""

import argparse
import json
import re
from hashlib import sha256
from pathlib import Path

import pypdfium2 as pdfium
from pypdf import PdfReader

from exam_baseline.pipeline.rendering.compiler import compile_document
from exam_baseline.thpt.models import COUNTS, Illustrations, Question
from exam_baseline.thpt.rendering import render
from tests.thpt.test_issue47 import TIKZ, fixture_bundle, fixture_question


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--compiler", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    receipt = {"synthetic": True, "compiler": str(args.compiler.resolve()), "cases": []}
    for with_figure in (False, True):
        folder = args.output / ("with-figure" if with_figure else "without-figure")
        folder.mkdir()
        raw = [
            fixture_question(part, n) for part, count in COUNTS.items() for n in range(1, count + 1)
        ]
        raw[0]["choices"] = dict(A=r"x^2+\cos x+C", B=r"$2\sqrt{3}$", C="{7}", D="1/2")
        raw[1]["choices"]["D"] = r"Dấu ~ và \ cùng {nhãn}, 50%, tiếng Việt Ω."
        drawings = Illustrations()
        if with_figure:
            raw[0]["choices"]["D"] = "Tam giác trong hình bên."
            raw[0]["illustration_request"] = "Vẽ tam giác với đỉnh (0,0), (2,0), (0,1)."
            drawings = Illustrations(drawings=[dict(question_id="P1-1", latex=TIKZ)])
        questions = [Question.model_validate(q) for q in raw]
        source = render(questions, drawings)
        assert b"PRIVATE_FIXTURE" not in source
        tex = folder / "fixture.tex"
        tex.write_bytes(source)
        result = {"case": folder.name, "tex_sha256": sha256(source).hexdigest()}
        try:
            compile_document(tex, compiler=args.compiler, timeout=45)
        except ValueError as exc:
            result.update(status="compile_failed", error=str(exc))
        else:
            pdf = tex.with_suffix(".pdf")
            reader = PdfReader(pdf)
            text = "\n".join(page.extract_text() for page in reader.pages)
            (folder / "extracted.txt").write_text(text, encoding="utf-8")
            document = pdfium.PdfDocument(pdf)
            try:
                for index in range(len(document)):
                    page = document[index]
                    bitmap = page.render(scale=1.2)
                    try:
                        bitmap.to_pil().save(folder / f"page-{index + 1}.png")
                    finally:
                        bitmap.close()
                        page.close()
            finally:
                document.close()
            log = tex.with_suffix(".log").read_text(encoding="utf-8", errors="replace")
            result.update(
                status="compiled",
                pages=len(reader.pages),
                pdf_sha256=sha256(pdf.read_bytes()).hexdigest(),
                layout_warnings=re.findall(
                    r"(?:Overfull|Underfull)[^\n]+|Missing character[^\n]+", log
                ),
            )
        receipt["cases"].append(result)
    paper, key = fixture_bundle(r"x^2+\cos x+C")
    for name, artifact in (("student-paper.json", paper), ("teacher-key.json", key)):
        (args.output / name).write_text(json.dumps(artifact, ensure_ascii=False, indent=2), "utf-8")
    (args.output / "receipt.json").write_text(json.dumps(receipt, indent=2), "utf-8")
    print(json.dumps(receipt))
    return int(any(case["status"] != "compiled" for case in receipt["cases"]))


if __name__ == "__main__":
    raise SystemExit(main())
