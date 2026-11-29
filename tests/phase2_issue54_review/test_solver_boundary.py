"""Pre-G1 synthetic review evidence through the real API; no Agentic integration.

Strict xfails retain proposed boundary requirements pending Phase 1/G1 review.
Run with --runxfail to observe the defects rather than count them as acceptance.
"""

import json
import socket
import subprocess
import threading
from copy import deepcopy
from types import SimpleNamespace

import httpx
import pytest
from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.core.contracts import Completion, ProviderError
from exam_baseline.thpt.contract_artifacts import content_hash, snapshot_path
from exam_baseline.thpt.models import Question
from exam_baseline.ui.jobs import _thpt_solver_input
from tests.api.test_ui_jobs import PAYLOAD, fixture_app, wait
from tests.api.test_ui_subjects import Replay


class BoundaryGap(AssertionError):
    """Only an observed integration gap may satisfy a strict expected failure."""


def require_boundary(condition, detail):
    if not condition:
        raise BoundaryGap(detail)


@pytest.fixture(autouse=True)
def forbid_external_execution(monkeypatch):
    def forbidden(*args, **kwargs):
        raise AssertionError("Issue #54 review attempted network or process execution")

    # Windows asyncio uses the stdlib's loopback socketpair for internal wakeups.
    # Exempt only its synchronous construction on the calling thread.
    local = threading.local()
    original_pair, original_connect = socket.socketpair, socket.socket.connect

    def internal_pair(*args, **kwargs):
        local.constructing_pair = True
        try:
            return original_pair(*args, **kwargs)
        finally:
            local.constructing_pair = False

    def guarded_connect(sock, address):
        if getattr(local, "constructing_pair", False):
            return original_connect(sock, address)
        return forbidden()

    monkeypatch.setattr(socket, "socketpair", internal_pair)
    monkeypatch.setattr(socket.socket, "connect", guarded_connect)
    for owner, name in (
        (socket.socket, "connect_ex"),
        (socket, "create_connection"),
        (httpx.HTTPTransport, "handle_request"),
        (httpx.AsyncHTTPTransport, "handle_async_request"),
        (subprocess, "Popen"),
    ):
        monkeypatch.setattr(owner, name, forbidden)


def synthetic_app(root, contract):
    if not contract:
        return fixture_app(root)
    providers = {role: Replay(role) for role in ("composer", "solver", "reviewer")}
    app = create_app(
        Settings.for_offline().model_copy(update={"latex_cache_dir": root / "_tex-cache"}),
        ui_output_root=root,
        pipeline_providers=providers,
    )
    return app, providers


@pytest.fixture
def case(tmp_path_factory, request):
    # Keep checkpoint paths below Windows MAX_PATH in this long worktree path.
    tmp_path = tmp_path_factory.mktemp("c")
    contract = getattr(request, "param", "math") == "geography"
    app, providers = synthetic_app(tmp_path, contract)
    payload = (
        {
            **PAYLOAD,
            "formatId": "thpt-geography",
            "subject": "\u0110\u1ecba L\u00fd",
            "durationMinutes": 50,
            "itemCount": 28,
        }
        if contract
        else PAYLOAD
    )
    index = 22 if contract else 16
    with TestClient(app) as client:
        started = client.post(
            "/api/exams/generate", json=payload, headers={"Idempotency-Key": "issue54-review"}
        )
        assert started.status_code == 202, started.text
        job = started.json()["jobId"]
        status = wait(client, job)
        assert status["status"] == "completed", status
        url = f"/api/exams/{job}"
        package = client.get(url).json()
        assert package["questions"][index]["stableId"] == "P3-1"
        harness = SimpleNamespace(
            app=app,
            client=client,
            providers=providers,
            job=job,
            url=url,
            root=tmp_path / job,
            package=package,
            index=index,
            contract=contract,
            reopen=lambda: synthetic_app(tmp_path, contract)[0],
            requests=[],
            error=None,
            entries=[
                {
                    "question_id": "P3-1",
                    "answer": "2",
                    "reasoning": "Synthetic.",
                    "status": "solved",
                }
            ],
        )

        async def complete(request):
            harness.requests.append(request)
            if harness.error:
                raise harness.error
            return Completion(
                text=json.dumps({"entries": harness.entries}), model="issue54-synthetic"
            )

        providers["solver"].complete = complete
        yield harness


def verify(case):
    return case.client.post(
        case.url + f"/questions/{case.index + 1}/verify",
        json={"revision": case.package["revision"]},
    )


def item(paper):
    return next(i for s in paper["sections"] for i in s["items"] if i["id"] == "p3-1")


def approve(case):
    for suffix, extra in (
        (f"/questions/{case.index + 1}/approve", {"reason": "Synthetic manual review control."}),
        ("/approve", {"contentHash": case.package["contentHash"]}),
    ):
        response = case.client.post(
            case.url + suffix,
            json={
                "revision": case.package["revision"],
                "reviewer": "synthetic-teacher",
                **extra,
            },
        )
        assert response.status_code == 200, response.text


@pytest.mark.parametrize(
    "answer,status,expected",
    [
        ("2", "solved", "matched"),
        ("3", "solved", "mismatched"),
        ("unresolved", "ambiguous", "needs_recheck"),
        ("unresolved", "unsolvable", "needs_recheck"),
    ],
)
def test_real_solver_outcomes_preserve_composer_key_and_other_questions(
    case, answer, status, expected
):
    case.entries[0].update(answer=answer, status=status)
    before = case.app.state.ui_jobs.get(case.job)
    result = verify(case)
    assert result.status_code == 200, result.text
    package = result.json()
    target = package["questions"][16]
    assert target["answerCheck"] == expected
    assert target["writerKey"] == target["key"] == "2"
    assert package["questions"][:16] == case.package["questions"][:16]
    assert package["questions"][17:] == case.package["questions"][17:]
    saved = case.app.state.ui_jobs.get(case.job)
    assert saved["rawQuestions"] == before["rawQuestions"]
    assert len(saved["solutions"]["entries"]) == 22
    assert len({e["question_id"] for e in saved["solutions"]["entries"]}) == 22
    assert len(case.requests) == 1
    assert len(case.providers["reviewer"].calls) == 1
    with case.app.state.ui_jobs.store.connect() as db:
        assert db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0] == 1


def test_actual_provider_request_is_blind_single_question_and_has_no_images(case):
    assert verify(case).status_code == 200
    request = case.requests[0]
    data = json.loads(request.user)
    assert set(data) == {"questions", "drawings", "output_schema"}
    assert data["drawings"] == {"drawings": []}
    assert len(data["questions"]) == 1
    assert set(data["questions"][0]) == {"id", "stem", "choices", "statements"}
    assert data["questions"][0]["id"] == "P3-1"
    assert "PRIVATE_BANK_KEY" not in request.user
    assert request.images == ()
    raw = case.app.state.ui_jobs.get(case.job)["rawQuestions"][16]
    question = Question.model_validate(raw)
    original = _thpt_solver_input(question, [])
    question.answer, question.solution = "999", "PRIVATE_COMPOSER_REASONING"
    assert _thpt_solver_input(question, []) == original
    assert '"answer"' not in json.dumps(original)
    assert '"solution"' not in json.dumps(original)


@pytest.mark.parametrize("case", ["math", "geography"], indirect=True)
@pytest.mark.parametrize("kind", ["foreign_id", "duplicate", "missing", "provider", "defer"])
def test_rejected_or_unavailable_results_do_not_mutate_job_or_snapshot(case, kind):
    if kind == "foreign_id":
        case.entries[0]["question_id"] = "P3-2"
    elif kind == "duplicate":
        case.entries *= 2
    elif kind == "missing":
        case.entries = []
    elif kind == "provider":
        case.error = ProviderError("synthetic_failure", "Offline model failure")
    else:
        # Current Solution has no typed Defer: fail closed, never fabricate a solve.
        case.entries = [{"kind": "defer", "reason": "insufficient_information"}]
    before = deepcopy(case.app.state.ui_jobs.get(case.job))
    snapshots = {p.relative_to(case.root): p.read_bytes() for p in case.root.rglob("*.json")}
    response = verify(case)
    assert response.status_code == (503 if kind == "provider" else 502), response.text
    assert len(case.requests) == (1 if kind in {"provider", "foreign_id"} else 2)
    assert case.app.state.ui_jobs.get(case.job) == before
    assert {
        p.relative_to(case.root): p.read_bytes() for p in case.root.rglob("*.json")
    } == snapshots


def test_stale_revision_and_missing_target_reject_before_provider(case):
    for number, revision, expected in (
        (17, case.package["revision"] + 1, 409),
        (99, case.package["revision"], 404),
    ):
        response = case.client.post(
            case.url + f"/questions/{number}/verify", json={"revision": revision}
        )
        assert response.status_code == expected, response.text
    assert case.requests == []


@pytest.mark.parametrize("case", ["math", "geography"], indirect=True)
def test_real_export_requires_teacher_and_uses_composer_key(case):
    export = case.url + "/export?type=TEACHER_KEY&format=json"
    assert case.client.get(export).status_code == 409
    case.entries[0]["answer"] = "3"
    response = verify(case)
    assert response.status_code == 200, response.text
    case.package = response.json()
    assert case.package["questions"][case.index]["answerCheck"] == "mismatched"
    assert case.client.get(export).status_code == 409
    approve(case)
    exported = case.client.get(export)
    assert exported.status_code == 200, exported.text
    if case.contract:
        entry = next(e for e in exported.json()["entries"] if e["questionId"] == "p3-1")
        assert entry["answer"] == "1"
    else:
        assert exported.json()["questions"][case.index]["answer"] == "2"


@pytest.mark.xfail(
    strict=True,
    raises=BoundaryGap,
    reason="#46: verify saves solutions without publishing contract",
)
@pytest.mark.parametrize("case", ["geography"], indirect=True)
def test_verification_publishes_coherent_student_status_and_hash(case):
    assert item(case.package["studentPaper"])["verificationStatus"] == "VERIFIED"
    response = verify(case)
    assert response.status_code == 200
    package = response.json()
    assert package["questions"][case.index]["status"] == "FLAGGED"  # Positive control.
    published = package["studentPaper"]
    assert package["contentHash"] == content_hash(published)
    require_boundary(
        item(published)["verificationStatus"] == "FLAGGED"
        and package["contentHash"] != case.package["contentHash"],
        f"API target FLAGGED; published={item(published)['verificationStatus']}; "
        f"hash_changed={package['contentHash'] != case.package['contentHash']}",
    )


@pytest.mark.xfail(
    strict=True,
    raises=BoundaryGap,
    reason="#46: changed verification retains prior teacher approvals",
)
@pytest.mark.parametrize("case", ["geography"], indirect=True)
def test_changed_verification_requires_fresh_teacher_approval(case):
    approve(case)
    case.entries[0]["answer"] = "3"
    response = verify(case)
    assert response.status_code == 200
    package = response.json()
    assert package["questions"][case.index]["answerCheck"] == "mismatched"
    # Check the actual download, so this does not only inspect an approval boolean.
    exported = case.client.get(case.url + "/export?type=STUDENT_EXAM&format=json")
    require_boundary(
        exported.status_code == 409
        and not package["approved"]
        and package["questions"][case.index]["questionApproval"] is None,
        f"export_http={exported.status_code}; approved={package['approved']}; "
        f"question_approved={package['questions'][case.index]['questionApproval'] is not None}",
    )


@pytest.mark.xfail(
    strict=True, raises=BoundaryGap, reason="#46: verify does not create a version/snapshot binding"
)
@pytest.mark.parametrize("case", ["geography"], indirect=True)
def test_verification_creates_durable_revision_without_overwriting_old_snapshot(case):
    old = case.package
    old_dir = snapshot_path(case.root, old["revision"], old["contentHash"])
    old_bytes = {p.name: p.read_bytes() for p in old_dir.iterdir() if p.is_file()}
    response = verify(case)
    assert response.status_code == 200
    current = response.json()
    assert current["questions"][case.index]["answerCheck"] == "mismatched"
    assert {p.name: p.read_bytes() for p in old_dir.iterdir() if p.is_file()} == old_bytes
    versions = case.app.state.ui_jobs.store.list_versions(case.job)
    new_dir = snapshot_path(case.root, current["revision"], current["contentHash"])
    restarted = case.reopen()
    with TestClient(restarted) as client:
        response = client.get(case.url)
        assert response.status_code == 200, response.text
        recovered = response.json()
    assert recovered["questions"][case.index]["answerCheck"] == "mismatched"
    assert recovered["revision"] == current["revision"]
    require_boundary(
        current["revision"] == old["revision"] + 1
        and versions[0]["revision"] == current["revision"]
        and new_dir != old_dir
        and new_dir.is_dir()
        and item(recovered["studentPaper"])["verificationStatus"] == "FLAGGED",
        f"revision={old['revision']}->{current['revision']}; "
        f"versions={[v['revision'] for v in versions]}; new_snapshot={new_dir != old_dir}; "
        f"recovered_published={item(recovered['studentPaper'])['verificationStatus']}",
    )


@pytest.mark.parametrize("answer", ["2.0", "2 cm", "000002"])
@pytest.mark.xfail(
    strict=True,
    raises=BoundaryGap,
    reason="#54: Fixed Solver Solution does not enforce P3 wire format",
)
def test_noncanonical_p3_finish_cannot_be_verified(case, answer):
    case.entries[0]["answer"] = answer
    response = verify(case)
    assert response.status_code == 200
    target = response.json()["questions"][case.index]
    require_boundary(
        target["answerCheck"] == "needs_recheck",
        f"Noncanonical P3 answer {answer!r}: {target['answerCheck']}/{target['status']}",
    )
