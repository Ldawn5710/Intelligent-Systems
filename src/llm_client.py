"""LLM 클라이언트 모듈 (05장 프롬프트 엔지니어링 & Google Gemini API / 로컬 Fallback 지원)."""

import json
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv(override=True)


class LLMClient:
    """Google Gemini API를 호출하거나, API Key가 없을 경우 로컬 시뮬레이션 모드로 동작합니다."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
        self.model = (model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")).strip()
        self.use_live_api = bool(self.api_key and self.api_key != "your_gemini_api_key_here")
        self._client = None

        if self.use_live_api:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
            except Exception:
                self.use_live_api = False

    def generate_json(self, system_prompt: str, user_prompt: str) -> Optional[dict]:
        """구조화된 JSON 응답을 생성합니다. API 미연결 시 None을 반환하여 에이전트 Fallback을 유도합니다."""
        if not self.use_live_api or self._client is None:
            return None

        try:
            from google.genai import types
            response = self._client.models.generate_content(
                model=self.model,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    response_mime_type="application/json",
                    temperature=0.2,
                ),
            )
            content = response.text
            return json.loads(content) if content else None
        except Exception:
            return None
