import json

from fastapi.testclient import TestClient

from exam_baseline.api.app import create_app
from exam_baseline.config import Settings
from exam_baseline.core.contracts import Completion
from exam_baseline.thpt.contract_artifacts import STUDENT, content_hash
from tests.api.test_ui_subjects import Replay, answer, wait


class VerificationReplay(Replay):
    def __init__(self, role):
        super().__init__(role)
        self.pending_ids = {"P1-1"}
        self.answer_overrides = {}
        self.reasoning = "Synthetic issue 46 verification"

    async def complete(self, prompt):
        if self.role != "solver":
            return await super().complete(prompt)
        data = json.loads(prompt.user)
        assert "PRIVATE_REPLAY_KEY" not in prompt.user
        assert all("answer" not in q and "solution" not in q for q in data["questions"])
        self.calls.append(data)
        return Completion(
            text=json.dumps(
                {
                    "entries": [
                        {
                            "question_id": question["id"],
                            "answer": self.answer_overrides.get(
                                question["id"], answer(question["id"])
                            ),
                            "reasoning": self.reasoning,
                            "status": (
                                "ambiguous" if question["id"] in self.pending_ids else "solved"
                            ),
                        }
                        for question in data["questions"]
                    ]
                }
            ),
            model="offline-test",
        )


def test_verification_projection_publishes_revision_and_keeps_approval_binding(tmp_path):
    providers = {role: VerificationReplay(role) for role in ("composer", "solver", "reviewer")}
    app = create_app(Settings.for_offline(), ui_output_root=tmp_path, pipeline_providers=providers)
    prompt = {
        "formatId": "thpt-chemistry",
        "subject": "Hóa Học",
        "grade": 12,
        "examType": "THPT_STANDARD",
        "durationMinutes": 50,
        "itemCount": 28,
    }

    with TestClient(app) as client:
        started = client.post(
            "/api/exams/generate", json=prompt, headers={"Idempotency-Key": "issue-46"}
        )
        job = started.json()["jobId"]
        assert wait(client, job)["status"] == "completed"

        url = f"/api/exams/{job}"
        initial = client.get(url).json()
        initial_revision = initial["revision"]
        initial_hash = initial["contentHash"]
        first_paper = initial["studentPaper"]
        snapshot = tmp_path / job / "_internal"
        original_files = {path: path.read_bytes() for path in snapshot.rglob("*.json")}
        first_item = first_paper["sections"][0]["items"][0]
        second_item = first_paper["sections"][0]["items"][1]
        assert first_item["verificationStatus"] == "PENDING"
        assert second_item["verificationStatus"] == "VERIFIED"
        assert first_paper["contentHash"] == content_hash(first_paper) == initial_hash
        assert "PRIVATE_REPLAY_KEY" not in json.dumps(first_paper)

        binding = {
            "revision": initial_revision,
            "contentHash": initial_hash,
            "reviewer": "Synthetic teacher",
        }
        initial_approval = client.post(url + "/approve", json=binding)
        assert initial_approval.status_code == 200
        approved_initial = initial_approval.json()["approval"]
        for number in (1, 2):
            assert (
                client.post(
                    f"{url}/questions/{number}/approve",
                    json={
                        "revision": initial_revision,
                        "reviewer": "Synthetic teacher",
                        "reason": "Synthetic manual review",
                    },
                ).status_code
                == 200
            )
        assert client.get(url + "/export?type=STUDENT_EXAM&format=json").status_code == 200

        providers["solver"].pending_ids.clear()
        verified_response = client.post(
            f"{url}/questions/1/verify", json={"revision": initial_revision}
        )
        assert verified_response.status_code == 200, verified_response.text
        verified = verified_response.json()
        assert verified["revision"] == initial_revision + 1
        assert verified["contentHash"] != initial_hash
        assert not verified["approved"]
        assert verified["questions"][0]["questionApproval"] is None
        assert verified["questions"][1]["questionApproval"] is not None
        assert json.loads((tmp_path / job / STUDENT).read_text("utf-8")) == verified["studentPaper"]
        assert all(path.read_bytes() == data for path, data in original_files.items())
        assert verified["questions"][0]["status"] == "VERIFIED"
        assert (
            verified["studentPaper"]["sections"][0]["items"][0]["verificationStatus"] == "VERIFIED"
        )
        assert (
            verified["studentPaper"]["contentHash"]
            == content_hash(verified["studentPaper"])
            == verified["contentHash"]
        )
        assert client.get(url + "/export?type=STUDENT_EXAM&format=json").status_code == 409

        historical = client.get(f"{url}/versions/{initial_revision}").json()
        assert historical["approval"] == approved_initial
        assert historical["studentPaper"] == first_paper
        assert historical["questions"][0]["status"] == "PENDING"
        assert historical["questions"][0]["questionApproval"] is not None
        stale = client.post(url + "/approve", json=binding)
        assert stale.status_code == 409
        assert stale.json()["error"]["code"] == "stale_revision"

        current = client.get(url).json()
        approved = client.post(
            url + "/approve",
            json={
                "revision": current["revision"],
                "contentHash": current["contentHash"],
                "reviewer": "Synthetic teacher",
            },
        )
        assert approved.status_code == 200, approved.text
        providers["solver"].answer_overrides["P1-2"] = "B"
        flagged_response = client.post(
            f"{url}/questions/2/verify", json={"revision": current["revision"]}
        )
        assert flagged_response.status_code == 200, flagged_response.text
        flagged = flagged_response.json()
        assert flagged["revision"] == current["revision"] + 1
        assert flagged["contentHash"] != current["contentHash"]
        assert not flagged["approved"]
        assert flagged["questions"][1]["questionApproval"] is None
        assert flagged["questions"][1]["status"] == "FLAGGED"
        assert flagged["studentPaper"]["sections"][0]["items"][1]["verificationStatus"] == "FLAGGED"
        assert (
            flagged["studentPaper"]["contentHash"]
            == content_hash(flagged["studentPaper"])
            == flagged["contentHash"]
        )
        assert client.get(url + "/export?type=STUDENT_EXAM&format=json").status_code == 409

        second_historical = client.get(f"{url}/versions/{current['revision']}").json()
        assert second_historical["studentPaper"] == current["studentPaper"]
        assert second_historical["approval"] == approved.json()["approval"]
        assert (
            client.post(
                url + "/approve",
                json={
                    "revision": flagged["revision"],
                    "contentHash": flagged["contentHash"],
                    "reviewer": "Synthetic teacher",
                },
            ).status_code
            == 200
        )
        assert (
            client.get(url + "/export?type=STUDENT_EXAM&format=json").json()
            == flagged["studentPaper"]
        )
        versions = client.get(url + "/versions").json()
        files = {path: path.read_bytes() for path in snapshot.rglob("*.json")}
        providers["solver"].reasoning = "Updated synthetic evidence for the same verdict"
        repeated = client.post(
            f"{url}/questions/2/verify", json={"revision": flagged["revision"]}
        ).json()
        assert repeated["revision"] == flagged["revision"]
        assert repeated["approved"]
        assert client.get(url + "/versions").json() == versions
        assert {path: path.read_bytes() for path in snapshot.rglob("*.json")} == files

    restarted = create_app(
        Settings.for_offline(), ui_output_root=tmp_path, pipeline_providers=providers
    )
    with TestClient(restarted) as client:
        loaded = client.get(f"/api/exams/{job}").json()
        assert loaded["revision"] == flagged["revision"]
        assert loaded["contentHash"] == flagged["contentHash"]
        repeated = client.post(
            f"/api/exams/{job}/questions/1/verify",
            json={"revision": loaded["revision"]},
        )
        assert repeated.status_code == 200, repeated.text
        repeated_package = repeated.json()
        assert repeated_package["revision"] == loaded["revision"]
        assert repeated_package["contentHash"] == loaded["contentHash"]
        assert repeated_package["studentPaper"] == loaded["studentPaper"]
        assert repeated_package["approval"] == loaded["approval"]
        assert client.get(url + "/versions").json() == versions
        assert {path: path.read_bytes() for path in snapshot.rglob("*.json")} == files
        assert client.get(f"{url}/versions/{initial_revision}").json() == historical
        assert (
            client.get(f"/api/exams/{job}/export?type=STUDENT_EXAM&format=json").json()
            == loaded["studentPaper"]
        )
