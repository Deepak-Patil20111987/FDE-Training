"""Thin wrapper around the Bedrock Converse API.

Code depends on the ``LLMClient`` protocol, so tests can pass a fake and never call AWS.
"""

import logging
from dataclasses import dataclass
from typing import Any, Protocol

from sdc.config import Settings, get_settings

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class LLMResponse:
    text: str
    input_tokens: int = 0
    output_tokens: int = 0

    def cost_usd(self, settings: Settings | None = None) -> float:
        s = settings or get_settings()
        return (
            self.input_tokens / 1000 * s.price_input_per_1k
            + self.output_tokens / 1000 * s.price_output_per_1k
        )


class LLMClient(Protocol):
    def converse(self, system: str, messages: list[dict[str, Any]]) -> LLMResponse: ...


class BedrockConverseClient:
    def __init__(self, settings: Settings | None = None, client: Any = None) -> None:
        self.settings = settings or get_settings()
        if client is None:
            import boto3

            client = boto3.client("bedrock-runtime", region_name=self.settings.aws_region)
        self._client = client

    def converse(self, system: str, messages: list[dict[str, Any]]) -> LLMResponse:
        response = self._client.converse(
            modelId=self.settings.bedrock_model_id,
            system=[{"text": system}],
            messages=messages,
            inferenceConfig={"temperature": 0.0, "maxTokens": 1024},
        )
        text = "".join(block.get("text", "") for block in response["output"]["message"]["content"])
        usage = response.get("usage", {})
        result = LLMResponse(text, usage.get("inputTokens", 0), usage.get("outputTokens", 0))
        logger.info(
            "converse model=%s in=%d out=%d cost_usd=%.6f",
            self.settings.bedrock_model_id,
            result.input_tokens,
            result.output_tokens,
            result.cost_usd(self.settings),
        )
        return result
