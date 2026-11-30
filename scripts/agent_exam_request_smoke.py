"""Mounted React regressions for exam intake; synthetic responses, zero inference.

Reuse the existing no-inference server. Every business/model route is intercepted;
generation and external network requests are forbidden. No exam is generated.
"""

import copy
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4

import httpx
from agent_capability_smoke import serve, stop_fixture_server

ROOT = Path(__file__).resolve().parents[1]


def observe(base):
    from playwright.sync_api import expect, sync_playwright

    results = []
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            channel="msedge" if os.name == "nt" else None, headless=True
        )
        cases = [
            ("draft", "soạn đề tiếng anh THPT cho tao", "Tiếng Anh", False, None),
            ("completed", "tạo đề toán thpt mới", "Toán Học", True, None),
            ("completed", "soạn đề tiếng anh THPT cho tao", "Tiếng Anh", True, None),
            ("paused", "tạo đề toán thpt mới", "Toán Học", True, None),
            ("running", "tạo đề toán thpt mới", "Toán Học", True, None),
            ("failed", "tạo đề toán thpt mới", "Toán Học", True, None),
            (
                "draft",
                "Chuẩn bị giúp cô bài kiểm tra tiếng Anh chuẩn tốt nghiệp",
                "Tiếng Anh",
                False,
                "compatible",
            ),
            (
                "draft",
                "Tạo một bài kiểm tra Toán theo mẫu tốt nghiệp fixture",
                None,
                False,
                "conflicting",
            ),
            ("completed", "Đừng tạo đề mới", None, False, "negated"),
            ("completed", "Tạo đề toán THPT mới được không?", None, False, "question"),
        ]
        chat_stories = {
            "Soạn đề THPT, 40 câu và 50 phút rồi mở đáp án": "missing_subject",
            "Soạn đề Toán THPT, 20 câu và 30 phút": "preset_consent",
            "Soạn đề": "template_extras",
            "Tạo đề Tiếng Anh THPT": "template_extras",
            "Tạo đề": "practice",
            "Tạo đề SAT Math 14 câu 35 phút, chủ đề phép tính tỷ lệ": "practice_complete",
            (
                "Tìm trên web đề SAT Math 12 câu trong 1 giờ, "
                "chủ đề đại số, mức độ vừa, kèm lời giải"
            ): "freestyle_web",
            (
                "Tạo đề tự do môn Toán 10 câu 25 phút, chỉ về đạo hàm, tham khảo SAT"
            ): "freestyle_unsupported",
            "Soạn đề Hóa 10 câu trong 25 phút": "freestyle_implicit",
            "Tạo đề ACT Math 30 câu": "freestyle_limits",
            "Tạo đề tự do IELTS Speaking 12 câu 25 phút": "freestyle_mode",
        }
        cases.extend(("draft", message, None, False, None) for message in chat_stories)
        cases.append(
            (
                "draft",
                "Làm bài kiểm tra pháp luật 12 câu trong 30 phút",
                None,
                False,
                "freestyle_hallucination",
            )
        )
        other_templates = {
            "Tạo đề Vật Lí THPT ưu tiên dao động": "Vật Lý",
            "Tạo đề Hóa THPT": "Hóa Học",
            "Tạo đề Sinh THPT": "Sinh Học",
            "Tạo đề THPT môn Sử": "Lịch Sử",
            "Tạo đề Địa lí THPT": "Địa Lý",
            "Tạo đề V ACT": "Tổng hợp",
        }
        cases.extend(
            ("draft", message, subject, False, None) for message, subject in other_templates.items()
        )
        for state, message, subject, fresh, model in cases:
            story = chat_stories.get(message)
            submitted, researched = [], []
            context = browser.new_context(reduced_motion="reduce")
            page = context.new_page()
            workspace, job = str(uuid4()), str(uuid4())
            progress = dict(
                jobId=job,
                status=state,
                executionVersion=1,
                checkpointVersion=1,
                stage=2,
                stageName="composer",
                percent=40,
                completedItems=16,
                totalItems=22,
                estimatedSecondsLeft=0,
                statusMessage=state,
                resumeAvailable=state == "paused",
            )
            source = dict(
                id=workspace,
                revision=1,
                mode="custom",
                title="Đề cũ phải giữ nguyên",
                createdAt="2026-11-28T00:00:00Z",
                draft="",
                messages=[],
                jobId=None if state == "draft" else job,
                jobStatus=None if state == "draft" else state,
                generationId=None if state == "draft" else job,
                generationStatus=None if state == "draft" else state,
                generationState=None if state == "draft" else progress,
                jobMeta=dict(subject="Tiếng Anh", durationMinutes=50, itemCount=40),
            )
            entries = {workspace: copy.deepcopy(source)}
            counters = dict(interpretations=0, evaluations=0, generation=0)
            errors, forbidden = [], []
            page.on("pageerror", lambda error, errors=errors: errors.append(str(error)))

            def route_request(
                route,
                *,
                forbidden=forbidden,
                counters=counters,
                model=model,
                message=message,
                entries=entries,
                source=source,
                progress=progress,
                job=job,
                story=story,
                workspace=workspace,
                submitted=submitted,
                researched=researched,
            ):
                request = route.request
                path = urlsplit(request.url).path
                if urlsplit(request.url).hostname in {"fonts.googleapis.com", "fonts.gstatic.com"}:
                    # Suppress existing external font assets; no external request is sent.
                    route.fulfill(content_type="text/css", body="")
                elif not request.url.startswith(base + "/"):
                    forbidden.append(request.url)
                    route.abort()
                elif path == "/agent/turn":
                    counters["interpretations"] += 1
                    if model is None:
                        forbidden.append("unexpected interpretation: " + message)
                        route.abort()
                        return
                    turn = request.post_data_json
                    params = {"family": "thpt", "subject": "Tiếng Anh"}
                    second = {"subject": "Toán Học"} if model == "conflicting" else params
                    if model == "question":
                        params = second = {"family": "thpt", "subject": "Toán Học"}
                    route.fulfill(
                        json={
                            "schemaVersion": "astra-semantic-v3",
                            "clientMessageId": turn["clientMessageId"],
                            "sourceContract": "astra-semantic-v3",
                            "frame": {
                                "schemaVersion": "astra-semantic-v3",
                                "dialogueAct": "QUESTION" if model == "question" else "REQUEST",
                                "goals": (
                                    [
                                        {
                                            "goal": "PREPARE_PRACTICE",
                                            "parameters": {
                                                "topic": "SAT Math",
                                                "count": 12,
                                                "minutes": 30,
                                            },
                                        }
                                    ]
                                    if model == "freestyle_hallucination"
                                    else [
                                        {"goal": "PREPARE_EXAM", "parameters": params},
                                        {"goal": "REQUEST_GENERATION", "parameters": second},
                                    ]
                                ),
                                "constraints": ["NO_EXECUTION"] if model == "negated" else [],
                            },
                        }
                    )
                elif path == "/api/exam-formats/evaluate":
                    counters["evaluations"] += 1
                    payload = request.post_data_json
                    route.fulfill(
                        json={
                            "status": "validated",
                            "formatId": payload["formatId"],
                            "formatVersion": payload["formatVersion"],
                        }
                    )
                elif path.startswith("/api/workspaces"):
                    if request.method == "PUT":
                        identifier = path.rsplit("/", 1)[1]
                        payload = request.post_data_json
                        previous = entries.get(identifier, {})
                        revision = previous.get("revision", 0) + 1
                        entries[identifier] = {
                            **previous,
                            **payload,
                            "id": identifier,
                            "revision": revision,
                            "createdAt": source["createdAt"],
                        }
                        route.fulfill(json={"revision": revision})
                    elif path == "/api/workspaces":
                        route.fulfill(json={"workspaces": list(entries.values())})
                    elif path.endswith("/changes"):
                        route.fulfill(json={"messages": [], "milestones": []})
                    else:
                        forbidden.append(path)
                        route.abort()
                elif story == "freestyle_web" and path == "/agent/research":
                    payload = request.post_data_json
                    researched.append(payload)
                    route.fulfill(
                        json={
                            "sources": [
                                {
                                    "title": "Nguồn giả lập",
                                    "url": "https://example.com/fixture",
                                    "snippet": "Dữ liệu kiểm thử",
                                }
                            ]
                        }
                    )
                elif path == "/agent/research":
                    forbidden.append(path)
                    route.abort()
                elif story and path == "/api/exams/generate" and request.method == "POST":
                    counters["generation"] += 1
                    submitted.append(request.post_data_json)
                    target = parse_qs(urlsplit(request.url).query)["workspace_id"][0]
                    assert target == workspace
                    progress.update(status="running", stage=2, stageName="composer")
                    entries[target].update(
                        jobId=job, jobStatus="running", generationId=job, generationStatus="running"
                    )
                    route.fulfill(
                        status=202, json={"jobId": job, "status": "queued", "executionVersion": 1}
                    )
                elif path.startswith("/api/exams/"):
                    if path.endswith("/preview"):
                        # Existing completed-exam preview is local rendering, not inference.
                        route.fulfill(
                            json={
                                "status": "failed",
                                "revision": 1,
                                "contentHash": "a" * 64,
                                "compilerAvailable": False,
                            }
                        )
                    elif path.endswith("/evaluate") and request.method == "POST":
                        counters["evaluations"] += 1
                        route.fulfill(json={"status": "validated"})
                    elif request.method != "GET":
                        counters["generation"] += 1
                        forbidden.append(path)
                        route.abort()
                    elif path.endswith("/status"):
                        route.fulfill(json=progress)
                    elif path.endswith("/events"):
                        route.fulfill(
                            content_type="text/event-stream",
                            body="data: " + json.dumps(progress) + "\n\n",
                        )
                    else:
                        route.fulfill(
                            json={
                                "examId": job,
                                "title": source["title"],
                                "subject": "Tiếng Anh",
                                "grade": 12,
                                "revision": 1,
                                "contentHash": "a" * 64,
                                "durationMinutes": 50,
                                "approved": False,
                                "warnings": [],
                                "questions": [],
                                "blueprint": {"examType": "THPT_STANDARD"},
                            }
                        )
                else:
                    route.continue_()

            page.route("**/*", route_request)
            page.goto(base)
            page.locator('.sidebar-exam[title="Đề cũ phải giữ nguyên"]').click()
            composer = page.get_by_role("textbox", name="Yêu cầu soạn đề", exact=True)

            def send(text, expected, *, composer=composer, page=page):
                composer.fill(text)
                composer.press("Enter")
                expect(page.get_by_text(expected, exact=False).last).to_be_visible(timeout=10000)

            if story == "missing_subject":
                send(message, "Bạn muốn ra đề môn nào?")
                assert not submitted
                send("Tiếng Anh", "Nhắn “Xác nhận tạo đề”")
                send("OK", "Mình đang chờ bạn chốt cấu hình")
                assert not submitted
                send("Xác nhận tạo đề", "Yêu cầu đã được nhận")
                assert len(submitted) == 1
                assert submitted[0]["formatId"] == "thpt-english"
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (40, 50)
                expect(page.get_by_text("Mình đã mở đáp án", exact=False)).to_have_count(0)
                progress.update(status="completed", stage=6, stageName="completed", percent=100)
                entries[workspace].update(jobStatus="completed", generationStatus="completed")
                expect(page.get_by_text("Mình đã mở đáp án", exact=False).last).to_be_visible(
                    timeout=10000
                )
                send("Xác nhận tạo đề", "Chưa có cấu hình đang chờ xác nhận")
            elif story == "template_extras":
                if message == "Soạn đề":
                    send(message, "Bạn muốn soạn theo mẫu nào?")
                    assert not submitted
                    send("Tiếng Anh THPT", "Bạn có thể gửi yêu cầu bổ sung trước khi chốt.")
                else:
                    send(message, "Bạn có thể gửi yêu cầu bổ sung trước khi chốt.")
                reply = page.locator(".chat-message-row.is-assistant").last.inner_text()
                assert "Tiếng Anh THPT" in reply
                assert "số câu" not in reply and "thời gian" not in reply and "phút" not in reply
                assert not submitted
                send("Yêu cầu bổ sung: Ưu tiên đọc hiểu", "Yêu cầu thêm Ưu tiên đọc hiểu")
                send("Không thêm gì", "Mình giữ yêu cầu đã ghi nhận")
                assert not submitted
                send("Không, tạo luôn", "Yêu cầu đã được nhận")
                assert len(submitted) == 1
                assert submitted[0]["formatId"] == "thpt-english"
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (40, 50)
                assert "Ưu tiên đọc hiểu" in submitted[0]["prompt"]
            elif story == "practice":
                send(message, "Bạn muốn soạn theo mẫu nào?")
                send("TOEIC 12 câu", "Bạn muốn bao nhiêu phút?")
                reply = page.locator(".chat-message-row.is-assistant").last.inner_text()
                assert "bao nhiêu câu" not in reply
                send("25", "Nhắn “Xác nhận tạo đề”")
                assert not submitted
                send("Tạo luôn", "Yêu cầu soạn đề luyện tập đã được nhận")
                assert len(submitted) == 1
                assert submitted[0]["formatId"] == "adjacent-toeic"
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (12, 25)
            elif story == "practice_complete":
                send(message, "Nhắn “Xác nhận tạo đề”")
                reply = page.locator(".chat-message-row.is-assistant").last.inner_text()
                assert "14 câu" in reply and "35 phút" in reply and "bao nhiêu" not in reply
                assert not submitted
                send("Đồng ý", "Yêu cầu soạn đề luyện tập đã được nhận")
                assert len(submitted) == 1
                assert submitted[0]["formatId"] == "adjacent-sat"
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (14, 35)
                assert "phép tính tỷ lệ" in submitted[0]["prompt"]
            elif story == "freestyle_limits":
                send(message, "số câu từ 4 đến 20")
                send("12", "Bạn muốn bao nhiêu phút?")
                send("30 phút", "Nhắn “Xác nhận tạo đề”")
                assert not submitted
                send("Tạo luôn", "Yêu cầu soạn đề luyện tập đã được nhận")
                assert len(submitted) == 1
                assert submitted[0]["formatId"] == "adjacent-act"
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (12, 30)
            elif story == "freestyle_web":
                send(message, "Nhắn “Xác nhận tạo đề”")
                reply = page.locator(".chat-message-row.is-assistant").last.inner_text()
                assert all(
                    text in reply for text in ("12 câu", "60 phút", "đại số", "vừa", "lời giải")
                )
                assert not researched and not submitted
                send("Đồng ý", "Yêu cầu soạn đề luyện tập đã được nhận")
                assert len(researched) == 1 and len(submitted) == 1
                assert (researched[0]["count"], researched[0]["minutes"]) == (12, 60)
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (12, 60)
                assert submitted[0]["formatId"] == "adjacent-sat"
                assert all(word in submitted[0]["prompt"] for word in ("đại số", "vừa", "lời giải"))
                assert submitted[0]["webSources"][0]["title"] == "Nguồn giả lập"
            elif story in {"freestyle_unsupported", "freestyle_implicit", "freestyle_mode"}:
                expected = {
                    "freestyle_unsupported": "chưa hỗ trợ đề tự do",
                    "freestyle_implicit": "chưa tạo được đề Hóa Học",
                    "freestyle_mode": "chưa hỗ trợ phần thi này",
                }
                send(message, expected[story])
                send("Xác nhận tạo đề", "Chưa có cấu hình đang chờ xác nhận")
                expect(page.get_by_role("region", name="Cấu hình đề thi từ yêu cầu")).to_have_count(
                    0
                )
                assert not submitted
            elif story == "preset_consent":
                send(message, "Dùng mẫu chuẩn và tạo đề")
                send("Xác nhận tạo đề", "Mẫu chuẩn có thông số khác yêu cầu ban đầu")
                assert not submitted
                send("Dùng mẫu chuẩn và tạo đề", "Yêu cầu đã được nhận")
                assert len(submitted) == 1
                assert (submitted[0]["itemCount"], submitted[0]["durationMinutes"]) == (22, 90)
            else:
                composer.fill(message)
                composer.press("Enter")
            if story:
                expect(page.get_by_role("dialog")).to_have_count(0)
            elif subject:
                card = page.get_by_role("region", name="Cấu hình đề thi từ yêu cầu")
                expect(card).to_be_visible()
                formats = page.request.get(f"{base}/api/exam-formats").json()["formats"]
                selected = next(format["id"] for format in formats if subject in format["subjects"])
                if message in other_templates:
                    prompt = (
                        "Nhắn “Xác nhận tạo đề”"
                        if "ưu tiên" in message
                        else "Bạn có thể gửi yêu cầu bổ sung trước khi chốt."
                    )
                    expect(page.get_by_text(prompt, exact=False).last).to_be_visible()
                expect(card.get_by_role("combobox", name="Chọn mẫu đề")).to_have_value(selected)
                expect(card.get_by_role("button", name="Tạo đề ngay", exact=True)).to_be_enabled()
                expect(page.get_by_role("dialog")).to_have_count(0)
            else:
                expected = (
                    "chưa hỗ trợ đề tự do"
                    if model == "freestyle_hallucination"
                    else "chưa thống nhất"
                    if model == "conflicting"
                    else "có 22 câu"
                    if model == "question"
                    else "có điều kiện hoặc mâu thuẫn"
                )
                expect(page.get_by_text(expected, exact=False).last).to_be_visible()
                expect(page.get_by_role("dialog")).to_have_count(0)
                expect(page.get_by_role("region", name="Cấu hình đề thi từ yêu cầu")).to_have_count(
                    0
                )
            assert len(entries) == (2 if fresh else 1), (state, message, entries)
            if fresh:
                # Typing/clearing the composer legitimately saves a new draft revision.
                # It must not alter the old exam, checkpoint, title or transcript.
                for key in source.keys() - {"revision"}:
                    assert entries[workspace][key] == source[key], (state, key)
                child = next(value for key, value in entries.items() if key != workspace)
                assert not child.get("jobId") and not child.get("generationId")
                assert child["messages"][0]["content"] == message
            assert counters["interpretations"] == (1 if model else 0), counters
            assert counters["evaluations"] == 0, counters
            should_generate = bool(story) and story not in {
                "freestyle_unsupported",
                "freestyle_implicit",
                "freestyle_mode",
            }
            assert (
                counters["generation"] == int(should_generate) and not forbidden and not errors
            ), (
                forbidden,
                errors,
            )
            results.append(
                {
                    "state": state,
                    "subject": subject,
                    "freshWorkspace": fresh,
                    "chatFlow": story,
                    **counters,
                }
            )
            context.close()
        browser.close()
    print(
        json.dumps(
            {
                "evidence": "MOUNTED_REACT_SYNTHETIC_FIXTURES",
                "cases": results,
                "realInference": 0,
                "generatedExams": 0,
            }
        )
    )


def main():
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    with tempfile.TemporaryDirectory(prefix="astra-intake-") as directory:
        process = subprocess.Popen(
            [sys.executable, __file__, "--serve", str(port), directory],
            cwd=ROOT,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        try:
            with httpx.Client(trust_env=False) as client:
                for _ in range(100):
                    try:
                        client.get(
                            f"http://127.0.0.1:{port}/api/health", timeout=0.3
                        ).raise_for_status()
                        break
                    except httpx.TransportError:
                        time.sleep(0.1)
                else:
                    raise TimeoutError("No-inference fixture server did not start")
            observe(f"http://127.0.0.1:{port}")
        finally:
            stop_fixture_server(process)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--serve"]:
        serve(int(sys.argv[2]), sys.argv[3])
    else:
        main()
