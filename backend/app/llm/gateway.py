"""Provider-neutral LiteLLM gateway with retries, fallback and dual tracing."""
import logging
import time
from typing import Any
from app.core.config import get_settings
from app.core.observability import observe_generation, record_event

logger = logging.getLogger(__name__)

class LLMGatewayError(RuntimeError):
    pass

class LLMGateway:
    def __init__(self, settings=None, completion=None):
        self.settings = settings or get_settings()
        self._completion = completion

    def generate(self, system: str, prompt: str, *, temperature: float = 0.2) -> str:
        started = time.perf_counter()
        model = getattr(self.settings, "llm_model", "injected")
        metadata = {"llm.model": model, "llm.provider": getattr(self.settings, "llm_provider", "injected")}
        # Prompt contents are excluded from telemetry by default to avoid PII leakage.
        with observe_generation("llm.generate", model=model, input_data={"system": system, "prompt": prompt}, metadata=metadata) as generation:
            try:
                if self._completion:
                    result = str(self._completion(system=system, prompt=prompt, temperature=temperature))
                    if generation is not None:
                        generation.update(output=result)
                    record_event("llm.completed", model=model, duration_ms=round((time.perf_counter()-started)*1000), fallback=False)
                    return result
                from litellm import completion
                provider = self.settings.llm_provider.lower()
                model = self.settings.llm_model
                if provider in {"groq", "openai"} and not model.startswith(f"{provider}/"):
                    model = f"{provider}/{model}"
                kwargs: dict[str, Any] = {
                    "model": model,
                    "messages": [{"role":"system","content":system},{"role":"user","content":prompt}],
                    "temperature": temperature,
                    "timeout": self.settings.llm_timeout_seconds,
                    "num_retries": self.settings.llm_max_retries,
                }
                if provider == "groq":
                    kwargs["api_key"] = self.settings.groq_api_key
                elif provider == "openai":
                    kwargs["api_key"] = self.settings.openai_api_key
                    if getattr(self.settings, "openai_base_url", ""):
                        kwargs["api_base"] = self.settings.openai_base_url
                else:
                    raise LLMGatewayError(f"Unsupported LLM provider: {provider}")
                response = completion(**kwargs)
                text = response.choices[0].message.content or ""
                if generation is not None:
                    generation.update(output=text)
                usage = getattr(response, "usage", None)
                record_event("llm.completed", model=model, duration_ms=round((time.perf_counter()-started)*1000),
                             prompt_tokens=getattr(usage, "prompt_tokens", None),
                             completion_tokens=getattr(usage, "completion_tokens", None), fallback=False)
                return text
            except LLMGatewayError:
                raise
            except Exception as exc:
                fallback = getattr(self.settings, "llm_fallback_model", "")
                if fallback:
                    try:
                        from litellm import completion
                        response = completion(
                            model=fallback,
                            messages=[{"role":"system","content":system},{"role":"user","content":prompt}],
                            timeout=self.settings.llm_timeout_seconds,
                        )
                        text = response.choices[0].message.content or ""
                        if generation is not None:
                            generation.update(output=text)
                        record_event("llm.completed", model=fallback, fallback=True,
                                     duration_ms=round((time.perf_counter()-started)*1000))
                        return text
                    except Exception as fallback_exc:
                        logger.exception("LLM fallback failed")
                        raise LLMGatewayError("Primary and fallback LLM requests failed") from fallback_exc
                logger.exception("LLM request failed")
                raise LLMGatewayError("LLM request failed") from exc

_gateway = LLMGateway()
def get_llm_gateway() -> LLMGateway:
    return _gateway
