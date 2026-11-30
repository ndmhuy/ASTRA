"""Verify chat PDF review and saved-exam navigation in the built React app."""

import os
import socket
import subprocess
import sys
import time
from io import BytesIO
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit
from uuid import uuid4

import httpx
from agent_capability_smoke import ROOT, stop_fixture_server
from playwright.sync_api import expect, sync_playwright
from pypdf import PdfWriter

APPROVE = "Đã kiểm tra, phê duyệt bản này"
OPEN_PDF = "Mở xem trước PDF để duyệt"
DATE = "2026-11-27T00:00:00Z"
HASH = "a" * 64


def fixtures():
    saved, packages = {}, {}
    for title, subject, mode in (
        ("Đề đang mở", "Toán Học", "custom"),
        ("Tên lưu riêng của đề cũ", "Sinh Học", "template"),
        ("Đề Sinh Học mở rộng", "Sinh Học", "custom"),
    ):
        workspace, job = str(uuid4()), str(uuid4())
        shown_title = f"Đề thi {subject}" if mode == "template" else title
        saved[workspace] = {
            "id": workspace,
            "schema_version": 1,
            "mode": mode,
            "title": title,
            "createdAt": DATE,
            "revision": 1,
            "draft": "",
            "messages": [],
            "jobId": job,
            "jobStatus": "completed",
            "jobMeta": {"subject": subject, "durationMinutes": 50, "itemCount": 1},
        }
        packages[job] = {
            "examId": job,
            "title": shown_title,
            "subject": subject,
            "grade": 12,
            "durationMinutes": 50,
            "revision": 1,
            "contentHash": HASH,
            "approved": False,
            "blueprint": {"examType": "THPT_STANDARD"},
            "questions": [
                {
                    "id": 1,
                    "part": "P1",
                    "stableId": "P1-1",
                    "examRevision": 1,
                    "stem": "Câu hỏi tổng hợp.",
                    "key": "A",
                    "choices": {"A": "A", "B": "B", "C": "C", "D": "D"},
                    "level": "NHAN_BIET",
                    "status": "VERIFIED",
                    "answerCheck": "matched",
                }
            ],
            "preview": {
                "status": "ready",
                "revision": 1,
                "contentHash": HASH,
                "sourceHash": HASH,
                "draft": True,
                "pdfUrl": f"/api/exams/{job}/preview.pdf",
                "pageCount": 1,
                "compilerAvailable": True,
            },
        }
    return saved, packages


def observe(base):
    saved, packages = fixtures()
    source, older, _ = saved.values()
    pdf = BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=595, height=842)
    writer.write(pdf)
    forbidden = []

    def fixture_route(route):
        request = route.request
        url = urlsplit(request.url)
        kind, _, item = url.path.removeprefix("/api/").partition("/")
        item_id, _, suffix = item.partition("/")
        if url.netloc != urlsplit(base).netloc:
            route.abort()
        elif kind == "workspaces" and not item:
            route.fulfill(json={"workspaces": list(saved.values())})
        elif kind == "workspaces" and suffix == "changes":
            route.fulfill(json={"messages": [], "milestones": []})
        elif kind == "workspaces" and request.method == "PUT" and item_id in saved:
            workspace = saved[item_id]
            workspace["revision"] += 1
            workspace["messages"] = request.post_data_json["messages"]
            route.fulfill(json={"revision": workspace["revision"]})
        elif kind == "exams" and item_id in packages and request.method == "GET":
            if suffix == "preview.pdf":
                route.fulfill(content_type="application/pdf", body=pdf.getvalue())
            elif suffix == "preview":
                route.fulfill(json=packages[item_id]["preview"])
            else:
                route.fulfill(json=packages[item_id])
        elif url.path == "/agent/turn" or kind == "exams":
            forbidden.append((request.method, url.path))
            route.abort()
        else:
            route.continue_()

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel="msedge" if os.name == "nt" else None, headless=True
        )
        page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        page.route("**/*", fixture_route)
        page.goto(base)
        page.locator(".welcome-enter-btn").click()
        current = page.locator('.sidebar-exam[aria-current="page"]')
        page.get_by_role("button", name=source["title"], exact=False).first.click()
        chat = page.get_by_role("textbox", name="Yêu cầu soạn đề", exact=True)
        reply = page.locator(".chat-message-row.is-assistant").last
        approve = page.get_by_role("button", name=APPROVE, exact=True)
        open_pdf = page.get_by_role("button", name=OPEN_PDF, exact=True)
        frame = page.locator('iframe[title="Student exam PDF preview"]')

        def send(message):
            chat.fill(message)
            chat.press("Enter")

        expect(open_pdf).to_be_visible()
        expect(approve).to_be_disabled()
        send("Mở PDF để duyệt")
        expect(approve).to_be_enabled()
        expect(open_pdf).to_have_count(0)
        expect(frame).to_have_attribute("src", packages[source["jobId"]]["preview"]["pdfUrl"])

        send("Tủ đề có gì?")
        expect(reply).to_contain_text("Đề thi Sinh Học")
        expect(current).to_have_attribute("title", source["title"])
        page.locator(".sidebar-collapse-btn").click()
        send("Mở tủ đề cũ")
        expect(page.locator(".sidebar-collapse-btn")).to_have_attribute("aria-expanded", "true")
        expect(current).to_have_attribute("title", source["title"])

        send("Mở lại đề “Đề thi Sinh Học” trong tủ đề đã lưu")
        expect(current).to_have_attribute("title", older["title"])
        expect(open_pdf).to_be_visible()
        expect(approve).to_be_disabled()
        open_pdf.click()
        expect(approve).to_be_enabled()
        expect(open_pdf).to_have_count(0)
        expect(frame).to_have_attribute("src", packages[older["jobId"]]["preview"]["pdfUrl"])

        send("Mở đề Vắng Mặt")
        expect(reply).to_contain_text("Chưa tìm thấy đề phù hợp")
        expect(current).to_have_attribute("title", older["title"])
        send("Mở đề Sinh")
        expect(reply).to_contain_text("Có nhiều đề phù hợp")
        expect(current).to_have_attribute("title", older["title"])
        assert not forbidden, forbidden
        browser.close()
    print("Chat/manual PDF review and exact, missing and ambiguous library titles passed.")


def main():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    with TemporaryDirectory(prefix="astra-chat-pdf-library-") as directory:
        server = subprocess.Popen(
            [
                sys.executable,
                str(ROOT / "scripts/agent_capability_smoke.py"),
                "--serve",
                str(port),
                directory,
            ],
            cwd=ROOT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        base = f"http://127.0.0.1:{port}"
        try:
            with httpx.Client(trust_env=False) as client:
                for _ in range(80):
                    try:
                        client.get(f"{base}/api/health", timeout=0.3).raise_for_status()
                        break
                    except httpx.TransportError as error:
                        if server.poll() is not None:
                            raise RuntimeError("Fixture server exited") from error
                        time.sleep(0.1)
                else:
                    raise TimeoutError("Fixture server did not start")
            observe(base)
        finally:
            stop_fixture_server(server)


if __name__ == "__main__":
    main()
