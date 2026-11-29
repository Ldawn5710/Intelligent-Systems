# 🎯 채용 공고 기반 역량 분석 및 학습 로드맵 생성기

사용자가 목표하는 **채용 공고(Job Description)**와 **현재 보유 역량**을 입력하면, Multi-Agent 시스템이 공고 요구사항을 분석하고 역량 갭(Gap)을 도출한 뒤 **RAG(Retrieval-Augmented Generation)** 기반으로 검증된 학습 리소스를 검색하여 **주차별 맞춤형 학습 로드맵**을 생성하는 AI Agent 프로젝트입니다.

---

## 📌 1. 프로젝트 개요 및 방식 선택

본 프로젝트는 지능형 시스템(Intelligent Systems) 수업에서 학습한 핵심 개념들을 실제 동작하는 서비스로 통합 구현했습니다.

- **선택한 구현 방식: AI Agent 방식 (Multi-Agent System + Tool Calling)**
  - **선택 이유**: 채용 공고 분석, 역량 갭 분석, 학습 로드맵 생성은 각기 다른 전문 역할이 필요하며, 특히 로드맵 생성 단계에서는 부족한 역량에 따라 외부 지식 베이스(RAG)를 **도구(Tool)로 호출**해 맞춤형 정보를 결합해야 하므로 **Multi-Agent 방식**을 채택했습니다.

| 적용 기술 / 개념 | 관련 수업 주차 | 프로젝트 내 구현 내용 |
| :--- | :--- | :--- |
| **텍스트 전처리 및 토큰화** | 02장 | `src/preprocessor.py`: 채용 공고 및 이력서 텍스트 정제, 불용어 제거, 기술 키워드 토큰화 |
| **임베딩 & 유사도 검색** | 03장 | `src/rag_store.py`: TF-IDF 벡터화 및 코사인 유사도(Cosine Similarity) 기반 역량 매칭 |
| **프롬프트 엔지니어링** | 05장 | `src/agents.py`: 역할 부여(Role Prompting) 및 JSON 구조화 출력 제어 |
| **RAG & Vector Store** | 06장, 11장 | `src/data/learning_resources.json` 지식 베이스 구축 및 부족 역량 맞춤 리소스 검색 |
| **AI Agent & Tool Calling** | 07~09장 | `RoadmapGeneratorAgent`가 RAG 검색 도구를 호출하여 학습 자료를 결합 |
| **Multi-Agent System** | 10장 | `JDAnalyzerAgent` → `GapAnalyzerAgent` → `RoadmapGeneratorAgent` 에이전트 간 순차 협업 |

---

## 🔄 2. 시스템 처리 흐름도 (System Architecture)

```mermaid
flowchart LR
    U[사용자 입력<br/>채용 공고 + 보유 역량] --> P[텍스트 전처리<br/>src/preprocessor.py]
    P --> R[ReAct Agent<br/>Thought → Action → Observation]
    R -->|Tool 1| T1[analyze_jd<br/>필수/우대 역량 추출]
    R -->|Tool 2| T2[analyze_gap<br/>역량 일치율 & 갭 분석]
    R -->|Tool 3| T3[search_learning_rag<br/>RAG 학습 자료 검색]
    RAG[(Vector Store<br/>learning_resources.json)] <-->|코사인 유사도| T3
    R -->|Tool 4| T4[build_roadmap<br/>주차별 학습 로드맵]
    R -->|Tool 5| T5[generate_interview_guide<br/>면접 예상 질문 & 답변]
    T4 & T5 --> OUT[결과 화면 출력<br/>Streamlit UI / CLI]
```

---

## 📂 3. 프로젝트 구조

```text
├── app.py                          # Streamlit 웹 UI 실행 파일
├── main.py                         # CLI 테스트 실행 파일
├── requirements.txt                # 필요 패키지 목록
├── .env.example                    # 환경변수 템플릿 (API Key 미포함)
├── .gitignore                      # 민감 정보(.env 등) 제외 설정
└── src/
    ├── preprocessor.py             # 텍스트 정제 및 토큰화
    ├── rag_store.py                # TF-IDF 임베딩 및 RAG 검색기
    ├── llm_client.py               # OpenAI API 연동 및 로컬 시뮬레이션 Fallback
    ├── agents.py                   # Multi-Agent 파이프라인 및 오케스트레이터
    └── data/
        ├── learning_resources.json # RAG용 직무 역량별 학습 리소스 DB
        └── sample_jds.py           # 테스트용 샘플 채용 공고 및 프로필
```

---

## 🚀 4. 설치 및 실행 방법

### 1) 패키지 설치
```bash
pip install -r requirements.txt
```

### 2) 환경 변수 설정
`.env.example`을 복사하여 `.env` 파일을 생성하고 Gemini API Key를 입력하세요.
```bash
cp .env.example .env
# .env 파일에 GEMINI_API_KEY=... 입력
```

### 3) 실행하기
- **웹 UI 실행 (Streamlit)**
  ```bash
  streamlit run app.py
  ```
- **CLI 실행 (터미널 테스트)**
  ```bash
  python main.py
  ```

