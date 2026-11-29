"""텍스트 전처리 및 토큰화 모듈 (02장: 텍스트 전처리와 토큰화 개념 적용)."""

import re
from typing import List


STOPWORDS_KO = {
    "및", "등", "위한", "대한", "기반", "활용", "경험", "이해", "능력",
    "개발", "설계", "구축", "운영", "관련", "사용", "가능", "우대", "필수",
}


def clean_text(text: str) -> str:
    """불필요한 공백, 특수문자, HTML 태그 등을 정제합니다."""
    if not text:
        return ""
    # HTML 태그 제거
    text = re.sub(r"<[^>]+>", " ", text)
    # 불릿 기호 및 특수문자 정리 (기술 스택 표기용 +, #, ., / 는 유지)
    text = re.sub(r"[•●▪▫■□▶▷★☆※]", " ", text)
    # 연속된 공백/줄바꿈 정리
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def tokenize_keywords(text: str) -> List[str]:
    """텍스트에서 기술/역량 관련 핵심 토큰을 추출합니다."""
    cleaned = clean_text(text).lower()
    # 영문/숫자/한글 및 기술 기호(+, #, .) 포함 토큰화
    tokens = re.findall(r"[a-zA-Z0-9가-힣+#.]{2,}", cleaned)
    return [t for t in tokens if t not in STOPWORDS_KO]

