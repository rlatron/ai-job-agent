import json
from typing import TypeVar

from google import genai
from openai import OpenAI
from pydantic import BaseModel


ResponseModelT = TypeVar("ResponseModelT", bound=BaseModel)


class LLMClient:
    def __init__(
        self,
        *,
        gemini_api_key: str | None = None,
        groq_api_key: str | None = None,
        gemini_model: str,
        groq_model: str,
    ) -> None:
        self.gemini_model = gemini_model
        self.groq_model = groq_model
        self.gemini_client = genai.Client(api_key=gemini_api_key) if gemini_api_key else None
        self.groq_client = (
            OpenAI(
                api_key=groq_api_key,
                base_url="https://api.groq.com/openai/v1",
            )
            if groq_api_key
            else None
        )

    def parse_response(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[ResponseModelT],
    ) -> ResponseModelT:
        last_error: Exception | None = None

        if self.gemini_client is not None:
            try:
                return self._call_gemini(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    response_model=response_model,
                )
            except Exception as exc:
                last_error = exc

        if self.groq_client is not None:
            try:
                return self._call_groq(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    response_model=response_model,
                )
            except Exception as exc:
                last_error = exc

        if last_error is not None:
            raise last_error

        raise ValueError("Neither GEMINI_API_KEY nor GROQ_API_KEY is configured.")

    def _call_gemini(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[ResponseModelT],
    ) -> ResponseModelT:
        response = self.gemini_client.models.generate_content(
            model=self.gemini_model,
            contents=f"{system_prompt}\n\n{user_prompt}",
            config={
                "response_mime_type": "application/json",
                "response_schema": response_model,
            },
        )

        parsed = getattr(response, "parsed", None)
        if parsed is not None:
            return parsed

        text = getattr(response, "text", None)
        if not text:
            raise ValueError("Gemini returned no structured output.")
        return response_model.model_validate_json(text)

    def _call_groq(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
        response_model: type[ResponseModelT],
    ) -> ResponseModelT:
        schema = response_model.model_json_schema()
        response = self.groq_client.chat.completions.create(
            model=self.groq_model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"{user_prompt}\n\n"
                        f"Return valid JSON matching this schema:\n{json.dumps(schema)}"
                    ),
                },
            ],
            response_format={"type": "json_object"},
        )

        content = response.choices[0].message.content
        if not content:
            raise ValueError("Groq returned no structured output.")
        return response_model.model_validate_json(content)
