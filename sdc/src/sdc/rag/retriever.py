"""SOP retrieval with citations (increment 2.3).

``LocalSopRetriever`` is a keyword baseline over ``data/sops`` for offline development and tests.
``KnowledgeBaseRetriever`` calls a Bedrock Knowledge Base once one exists.
"""

import re
from pathlib import Path
from typing import Any, Protocol

from sdc.config import get_settings
from sdc.models import Citation


class Retriever(Protocol):
    def retrieve(self, query: str, k: int = 3) -> list[Citation]: ...


def _tokens(text: str) -> set[str]:
    return set(re.findall(r"[a-z]{3,}", text.lower()))


class LocalSopRetriever:
    def __init__(self, sop_dir: Path | None = None) -> None:
        sop_dir = sop_dir or get_settings().data_dir / "sops"
        self._sections: list[Citation] = []
        for path in sorted(sop_dir.glob("*.md")):
            for chunk in re.split(r"^## ", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
                title, _, body = chunk.partition("\n")
                self._sections.append(
                    Citation(document=path.name, section=title.strip(), snippet=body.strip())
                )

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        q = _tokens(query)
        scored = [(len(q & _tokens(c.section + " " + c.snippet)), c) for c in self._sections]
        return [c for score, c in sorted(scored, key=lambda x: -x[0]) if score > 0][:k]


class KnowledgeBaseRetriever:
    def __init__(self, knowledge_base_id: str | None = None, client: Any = None) -> None:
        settings = get_settings()
        self.kb_id = knowledge_base_id or settings.knowledge_base_id
        if not self.kb_id:
            raise ValueError("Set SDC_KNOWLEDGE_BASE_ID to use the Bedrock Knowledge Base")
        if client is None:
            import boto3

            client = boto3.client("bedrock-agent-runtime", region_name=settings.aws_region)
        self._client = client

    def retrieve(self, query: str, k: int = 3) -> list[Citation]:
        response = self._client.retrieve(
            knowledgeBaseId=self.kb_id,
            retrievalQuery={"text": query},
            retrievalConfiguration={"vectorSearchConfiguration": {"numberOfResults": k}},
        )
        citations = []
        for result in response.get("retrievalResults", []):
            uri = result.get("location", {}).get("s3Location", {}).get("uri", "unknown")
            # TODO(2.3): put section titles in chunk metadata at ingest time so they can be cited here.
            section = result.get("metadata", {}).get("section", "")
            citations.append(Citation(document=uri, section=section, snippet=result["content"]["text"][:500]))
        return citations
