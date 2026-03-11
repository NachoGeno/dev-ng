"""Extended LLM API Service for Gateway Softrigx.

Adds support for Anthropic Claude and Ollama (local models) on top of
Odoo 19's native OpenAI + Google providers.

Both new providers use the OpenAI Chat Completions-compatible format
where possible, with Anthropic using its native Messages API.
"""
import json
import logging
import os

from odoo.exceptions import UserError

from odoo.addons.ai.utils.llm_api_service import LLMApiService
from odoo.addons.ai.utils.llm_providers import PROVIDERS, Provider

_logger = logging.getLogger(__name__)

# -------------------------------------------------------------------------
# Register new providers into Odoo's PROVIDERS list (idempotent)
# -------------------------------------------------------------------------
_GATEWAY_PROVIDERS_REGISTERED = False

ANTHROPIC_MODELS = [
    ("claude-sonnet-4-20250514", "Claude Sonnet 4"),
    ("claude-3-7-sonnet-20250219", "Claude 3.7 Sonnet"),
    ("claude-3-5-sonnet-20241022", "Claude 3.5 Sonnet v2"),
    ("claude-3-5-haiku-20241022", "Claude 3.5 Haiku"),
    ("claude-3-opus-20240229", "Claude 3 Opus"),
]

OLLAMA_MODELS = [
    ("ollama/llama3.3", "Llama 3.3 (Ollama)"),
    ("ollama/llama3.1", "Llama 3.1 (Ollama)"),
    ("ollama/mistral", "Mistral (Ollama)"),
    ("ollama/mixtral", "Mixtral (Ollama)"),
    ("ollama/qwen2.5", "Qwen 2.5 (Ollama)"),
    ("ollama/deepseek-r1", "DeepSeek R1 (Ollama)"),
    ("ollama/phi4", "Phi-4 (Ollama)"),
    ("ollama/gemma2", "Gemma 2 (Ollama)"),
]


def register_gateway_providers():
    """Add Anthropic and Ollama to the global PROVIDERS list (once)."""
    global _GATEWAY_PROVIDERS_REGISTERED
    if _GATEWAY_PROVIDERS_REGISTERED:
        return
    _GATEWAY_PROVIDERS_REGISTERED = True

    existing_names = {p.name for p in PROVIDERS}

    if 'anthropic' not in existing_names:
        PROVIDERS.append(Provider(
            name="anthropic",
            display_name="Anthropic",
            embedding_model="",
            llms=ANTHROPIC_MODELS,
        ))

    if 'ollama' not in existing_names:
        PROVIDERS.append(Provider(
            name="ollama",
            display_name="Ollama (Local)",
            embedding_model="",
            llms=OLLAMA_MODELS,
        ))

    _logger.info("Gateway: Registered Anthropic (%d models) and Ollama (%d models) providers",
                 len(ANTHROPIC_MODELS), len(OLLAMA_MODELS))


class GatewayLLMApiService(LLMApiService):
    """Extended LLM API Service with Anthropic and Ollama support."""

    def __init__(self, env, provider='openai'):
        if provider in ('anthropic', 'ollama'):
            self.provider = provider
            self.env = env
            if provider == 'anthropic':
                self.base_url = "https://api.anthropic.com"
            else:
                ollama_url = (
                    env["ir.config_parameter"].sudo().get_param("gateway.ollama_base_url")
                    or os.getenv("GATEWAY_OLLAMA_URL")
                    or "http://localhost:11434"
                )
                self.base_url = ollama_url.rstrip('/')
        else:
            super().__init__(env, provider)

    def _get_api_token(self):
        if self.provider == 'anthropic':
            key = (
                self.env["ir.config_parameter"].sudo().get_param("gateway.anthropic_key")
                or os.getenv("GATEWAY_ANTHROPIC_TOKEN")
            )
            if key:
                return key
            raise UserError(self.env._("No API key set for Anthropic. Set 'gateway.anthropic_key' in System Parameters."))

        if self.provider == 'ollama':
            return ""

        return super()._get_api_token()

    def _request_llm(self, *args, **kwargs):
        if self.provider == 'anthropic':
            return self._request_llm_anthropic(*args, **kwargs)
        if self.provider == 'ollama':
            return self._request_llm_ollama(*args, **kwargs)
        return super()._request_llm(*args, **kwargs)

    def _build_tool_call_response(self, tool_call_id, return_value):
        if self.provider == 'anthropic':
            return {
                "role": "user",
                "content": [{
                    "type": "tool_result",
                    "tool_use_id": tool_call_id,
                    "content": str(return_value),
                }],
            }
        if self.provider == 'ollama':
            return {
                "role": "tool",
                "tool_call_id": tool_call_id,
                "content": str(return_value),
            }
        return super()._build_tool_call_response(tool_call_id, return_value)

    # -----------------------------------------------------------------
    # Anthropic Claude — Messages API
    # https://docs.anthropic.com/en/docs/build-with-claude/tool-use
    # -----------------------------------------------------------------
    def _request_llm_anthropic(
        self, llm_model, system_prompts, user_prompts, tools=None,
        files=None, schema=None, temperature=0.2, inputs=(), web_grounding=False,
    ):
        system_text = "\n\n".join(system_prompts) if system_prompts else ""

        messages = list(inputs or [])

        user_content = []
        for prompt in (user_prompts or []):
            user_content.append({"type": "text", "text": prompt})

        if user_content:
            messages.append({"role": "user", "content": user_content})

        body = {
            "model": llm_model,
            "max_tokens": 4096,
            "temperature": temperature,
            "messages": messages,
        }
        if system_text:
            body["system"] = system_text

        if tools:
            body["tools"] = [{
                "name": tool_name,
                "description": tool_description,
                "input_schema": tool_parameter_schema,
            } for tool_name, (tool_description, __, __, tool_parameter_schema) in tools.items()]

        headers = {
            "x-api-key": self._get_api_token(),
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }

        response_data = self._request(
            method="post",
            endpoint="/v1/messages",
            headers=headers,
            body=body,
        )

        return self._parse_anthropic_response(response_data, inputs)

    def _parse_anthropic_response(self, response_data, inputs):
        to_call = []
        response = []
        next_inputs = list(inputs or [])

        content_blocks = response_data.get("content", [])
        has_tool_use = any(b.get("type") == "tool_use" for b in content_blocks)

        for block in content_blocks:
            if block.get("type") == "tool_use":
                to_call.append((
                    block["name"],
                    block["id"],
                    block.get("input", {}),
                ))
                next_inputs.append({
                    "role": "assistant",
                    "content": [block],
                })
            elif block.get("type") == "text" and not has_tool_use:
                if text := block.get("text", "").strip():
                    response.append(text)

        return response, to_call, next_inputs

    # -----------------------------------------------------------------
    # Ollama — OpenAI Chat Completions compatible
    # https://github.com/ollama/ollama/blob/main/docs/openai.md
    # -----------------------------------------------------------------
    def _request_llm_ollama(
        self, llm_model, system_prompts, user_prompts, tools=None,
        files=None, schema=None, temperature=0.2, inputs=(), web_grounding=False,
    ):
        actual_model = llm_model.replace("ollama/", "", 1) if llm_model.startswith("ollama/") else llm_model

        messages = []

        if system_prompts:
            messages.append({
                "role": "system",
                "content": "\n\n".join(system_prompts),
            })

        for inp in (inputs or []):
            if isinstance(inp, dict) and "role" in inp:
                messages.append(inp)

        for prompt in (user_prompts or []):
            messages.append({"role": "user", "content": prompt})

        body = {
            "model": actual_model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }

        if tools:
            body["tools"] = [{
                "type": "function",
                "function": {
                    "name": tool_name,
                    "description": tool_description,
                    "parameters": tool_parameter_schema,
                },
            } for tool_name, (tool_description, __, __, tool_parameter_schema) in tools.items()]

        if schema:
            body["format"] = schema

        headers = {"Content-Type": "application/json"}

        response_data = self._request(
            method="post",
            endpoint="/v1/chat/completions",
            headers=headers,
            body=body,
            timeout=120,
        )

        return self._parse_ollama_response(response_data, inputs)

    def _parse_ollama_response(self, response_data, inputs):
        to_call = []
        response = []
        next_inputs = list(inputs or [])

        choices = response_data.get("choices", [])
        for choice in choices:
            message = choice.get("message", {})
            tool_calls = message.get("tool_calls", [])

            if tool_calls:
                next_inputs.append(message)
                for tc in tool_calls:
                    func = tc.get("function", {})
                    args = func.get("arguments", "{}")
                    if isinstance(args, str):
                        try:
                            args = json.loads(args)
                        except json.JSONDecodeError:
                            args = {}
                    to_call.append((
                        func.get("name", ""),
                        tc.get("id", ""),
                        args,
                    ))
            else:
                if text := message.get("content", "").strip():
                    response.append(text)

        return response, to_call, next_inputs
