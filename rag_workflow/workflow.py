"""The public retrieval entry point; failures have explicit machine-readable gaps."""

from pathlib import Path

from .document_loader import load_documents
from .existing_corpus import search_existing
from .models import CONFIG, Gap, RetrievalRequest, RetrievalResponse
from .query_parser import parse
from .retriever import retrieve


def run(payload: dict, corpus_path: Path) -> RetrievalResponse:
    return _run(payload, lambda: load_documents(corpus_path))


def run_documents(
    payload: dict, documents, corpus_sha256: str, corpus_info=None, search_params=None
) -> RetrievalResponse:
    """Use the same pipeline with an in-memory local collection."""
    if corpus_info is not None:
        return search_existing(
            payload, documents, corpus_info["snapshot"], corpus_sha256, search_params=search_params
        )
    return _run(payload, lambda: (documents, corpus_sha256), search_params=search_params)


def _run(payload, loader, search_params=None) -> RetrievalResponse:
    response = RetrievalResponse()
    try:
        if not isinstance(payload, dict):
            raise Gap("invalid_request", "Request must be a JSON object.")
        request_data = dict(payload)
        if request_data.get("mode") is None:
            request_data.pop("mode", None)
        try:
            request = RetrievalRequest(**request_data)
        except TypeError as exc:
            raise Gap("invalid_request", "Unknown or missing request fields.") from exc
        response.mode = request.mode
        response.ranking_method = CONFIG.get("ranking_versions", {}).get(
            request.mode, CONFIG["ranking_version"]
        )
        response.resolved_scope = parse(request)
        documents, response.corpus_sha256 = loader()
        response.documents = retrieve(
            documents,
            response.resolved_scope,
            request.top_k,
            mode=request.mode,
            search_params=search_params,
        )
        response.status = "success"
    except Gap as exc:
        response.gaps.append({"code": exc.code, "message": str(exc)})
    return response
