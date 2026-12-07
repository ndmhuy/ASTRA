"""Validate frontend requests before any retrieval or model call."""

import json
from datetime import datetime
from importlib.resources import files
from typing import Annotated, Literal
from uuid import UUID

from pydantic import AwareDatetime, ConfigDict, Field, StringConstraints, model_validator

from exam_baseline.core.models import Model
from exam_baseline.thpt.models import Slot
from exam_baseline.thpt.subjects import DURATION, PROFILES, FormatId, subject_catalog
from exam_baseline.ui.input_documents import (
    POLICY,
    DocumentId,
    DocumentIds,
    DocumentInfo,
    DocumentKind,
)
from exam_baseline.vact.models import Slot as VactSlot


class InputDocumentRef(Model):
    id: DocumentId
    kind: DocumentKind


class ExamInputSpec(Model):
    schemaVersion: Literal["exam-input-spec-v1"] = "exam-input-spec-v1"
    topics: list[str] = Field(default_factory=list, max_length=12)
    difficulty: str | None = Field(default=None, max_length=200)
    requirements: list[str] = Field(default_factory=list, max_length=20)
    sourcePreference: Literal["attachments", "web", "default", "no_web"] = "default"
    documents: list[InputDocumentRef] = Field(default_factory=list, max_length=POLICY["max_files"])


class DocumentKindUpdateRequest(Model):
    kind: DocumentKind


def format_catalog(*, demo_mode: bool = False) -> list[dict]:
    resources = files("exam_baseline.resources").joinpath("exam_formats")
    return [
        json.loads(resources.joinpath(name).read_text(encoding="utf-8"))
        for name in ("thpt_math_v1.json", "vact_v1.json")
    ] + [dict(item, available=not demo_mode) for item in subject_catalog()]


class GenerateRequest(Model):
    formatId: Literal["thpt-math"] = "thpt-math"
    formatVersion: Literal["1"] = "1"
    subject: Literal["Toán Học"]
    grade: Literal[12]
    examType: Literal["THPT_STANDARD"]
    durationMinutes: Literal[90]
    itemCount: Literal[22]
    prompt: str = Field(default="", max_length=10000)
    uploadedFiles: DocumentIds = Field(default_factory=list)
    inputSpec: ExamInputSpec | None = None
    slots: list[Slot] | None = None

    @model_validator(mode="after")
    def validate_slots(self):
        if self.slots is not None:
            from exam_baseline.thpt.models import Request

            Request(slots=self.slots)
        return self


class VactGenerateRequest(Model):
    formatId: Literal["vact"] = "vact"
    formatVersion: Literal["1"] = "1"
    subject: Literal["Tổng hợp"]
    grade: Literal[12]
    examType: Literal["DGNL_DHQG"]
    durationMinutes: Literal[150]
    itemCount: Literal[120]
    prompt: str = Field(default="", max_length=10000)
    uploadedFiles: DocumentIds = Field(default_factory=list)
    inputSpec: ExamInputSpec | None = None
    slots: list[VactSlot] | None = None

    @model_validator(mode="after")
    def validate_slots(self):
        if self.slots is not None:
            from exam_baseline.vact.models import Request as VactRequest

            VactRequest(slots=self.slots)
        return self


class SubjectGenerateRequest(Model):
    formatId: FormatId
    formatVersion: Literal["1"] = "1"
    subject: str
    grade: Literal[12]
    examType: Literal["THPT_STANDARD"]
    durationMinutes: Literal[DURATION]
    itemCount: int = Field(strict=True)
    prompt: str = Field(default="", max_length=10000)
    uploadedFiles: DocumentIds = Field(default_factory=list)
    inputSpec: ExamInputSpec | None = None

    @model_validator(mode="after")
    def validate_format(self):
        profile = PROFILES[self.formatId]
        if self.subject != profile.subject or self.itemCount != len(profile.ids):
            raise ValueError("Subject and item count must agree with the selected THPT format")
        return self


class AdjacentSource(Model):
    title: str = Field(min_length=1, max_length=200)
    url: str = Field(min_length=10, max_length=500)
    snippet: str = Field(default="", max_length=600)


class AdjacentGenerateRequest(Model):
    formatId: Literal[
        "adjacent-sat",
        "adjacent-ielts",
        "adjacent-toeic",
        "adjacent-toefl",
        "adjacent-act",
    ]
    formatVersion: Literal["1"] = "1"
    adjacentTopicId: Literal["sat", "ielts", "toeic", "toefl", "act"]
    subject: str = Field(min_length=1, max_length=80)
    grade: int = Field(default=12, ge=1, le=12)
    examType: Literal["CUSTOM"] = "CUSTOM"
    durationMinutes: int = Field(ge=5, le=180, strict=True)
    itemCount: int = Field(ge=4, le=20, strict=True)
    prompt: str = Field(default="", max_length=10000)
    uploadedFiles: DocumentIds = Field(default_factory=list)
    inputSpec: ExamInputSpec | None = None
    webSources: list[AdjacentSource] = Field(default_factory=list, max_length=8)


ExamGenerateRequest = (
    GenerateRequest | VactGenerateRequest | SubjectGenerateRequest | AdjacentGenerateRequest
)


class ExamVersionRef(Model):
    jobId: UUID
    revision: int = Field(ge=1)


class WorkspaceMessage(Model):
    model_config = ConfigDict(str_strip_whitespace=False)

    id: str
    role: Literal["user", "assistant", "system"]
    content: str
    timestamp: datetime
    examVersion: ExamVersionRef | None = None
    recorded: bool = False
    agentTurn: bool = False


class WorkspaceContent(Model):
    model_config = ConfigDict(str_strip_whitespace=False)

    schema_version: Literal[1] = 1
    mode: Literal["template", "custom"]
    title: str
    draft: str
    messages: list[WorkspaceMessage]
    inputDocuments: list[DocumentInfo] = Field(default_factory=list, max_length=POLICY["max_files"])

    def storage_content(self, *exclude: str) -> dict:
        content = self.model_dump(mode="json", exclude={"messages", *exclude})
        if "inputDocuments" not in self.model_fields_set:
            content.pop("inputDocuments", None)
        content["messages"] = [
            item.model_dump(mode="json", exclude_unset=True) for item in self.messages
        ]
        return content


class WorkspaceDraft(WorkspaceContent):
    revision: int = Field(ge=0, strict=True)


class WorkspaceImport(WorkspaceContent):
    createdAt: AwareDatetime
    jobId: UUID | None


class WorkspaceBranchRequest(Model):
    destinationId: UUID
    messageId: str = Field(min_length=1, max_length=256)
    copyCurrent: bool = False


class PreviewRequest(Model):
    revision: int = Field(ge=1)
    contentHash: str = Field(pattern=r"^[a-f0-9]{64}$")


class ApprovalRequest(PreviewRequest):
    reviewer: str = Field(min_length=1, max_length=120)


class RevisionRequest(Model):
    revision: int = Field(ge=1)


class GenerationControlRequest(Model):
    schemaVersion: Literal["astra-generation-control-v1"] = "astra-generation-control-v1"
    executionVersion: int = Field(ge=1, strict=True)


class QuestionApprovalRequest(RevisionRequest):
    reviewer: str = Field(min_length=1, max_length=120)
    reason: str = Field(default="", max_length=1000)


class WorkspaceRestoreRequest(RevisionRequest):
    jobId: UUID
    targetJobId: UUID
    targetRevision: int = Field(ge=1)


class EditRequest(RevisionRequest):
    question: dict


class RegenerateRequest(RevisionRequest):
    instruction: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)
    ] = "Sửa câu hỏi và kiểm tra lại lời giải."
    preserveAnswer: bool = Field(default=False, strict=True)
    stableId: str | None = Field(default=None, pattern=r"^(?:P[123]-[1-9][0-9]?|q[1-9][0-9]{0,2})$")
