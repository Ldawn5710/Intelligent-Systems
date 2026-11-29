"""임베딩 기반 학습 리소스 Vector Store & RAG 검색 모듈 (03장, 06장, 11장 개념 적용)."""

import json
from pathlib import Path
from typing import Dict, List, Any
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from src.preprocessor import clean_text


class LearningResourceRAG:
    """학습 리소스 지식 베이스를 임베딩(TF-IDF)하여 코사인 유사도로 검색하는 RAG 저장소."""

    def __init__(self, data_path: str | Path | None = None):
        if data_path is None:
            data_path = Path(__file__).parent / "data" / "learning_resources.json"
        self.data_path = Path(data_path)
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.doc_matrix = None
        self._load_and_index()

    def _load_and_index(self) -> None:
        with open(self.data_path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)

        corpus = [
            clean_text(f"{doc['skill']} {doc['category']} {doc['description']} {' '.join(doc['resources'])}")
            for doc in self.documents
        ]
        self.doc_matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """질의(부족 역량/키워드)와 가장 유사한 학습 리소스 top_k개를 반환합니다."""
        if not query or self.doc_matrix is None:
            return []

        query_vec = self.vectorizer.transform([clean_text(query)])
        similarities = cosine_similarity(query_vec, self.doc_matrix).flatten()
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            score = float(similarities[idx])
            if score > 0.0:
                doc = dict(self.documents[idx])
                doc["similarity_score"] = round(score, 4)
                results.append(doc)
        return results

