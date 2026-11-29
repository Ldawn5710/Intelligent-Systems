"""Agentic AI 모듈 (07~10장: ReAct 패턴, Tool Calling, 자율적 추론 루프 적용)."""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List

from src.llm_client import LLMClient
from src.preprocessor import clean_text, tokenize_keywords
from src.rag_store import LearningResourceRAG


KNOWN_SKILLS = [
    "Python", "Java", "Spring", "Spring Framework", "Spring Boot", "JavaScript",
    "TypeScript", "HTML", "CSS", "React", "Vue", "Node.js",
    "RAG", "AI Agent", "Tool Calling", "LangChain", "LangGraph",
    "Prompt Engineering", "Vector DB", "FastAPI", "Django", "Flask",
    "Docker", "Kubernetes", "SQL", "Oracle", "RDBMS", "PostgreSQL", "MySQL",
    "PyTorch", "Git", "GitHub", "AWS", "asyncio", "API", "EAI", "e-HR",
]


@dataclass
class AgentResult:
    """Agentic AI 실행 결과를 담는 데이터 클래스."""
    mode: str
    jd_analysis: Dict[str, Any]
    gap_analysis: Dict[str, Any]
    roadmap: Dict[str, Any]
    interview_guide: List[Dict[str, Any]] = field(default_factory=list)
    logs: List[str] = field(default_factory=list)


class CareerAgentTools:
    """에이전트가 자율적으로 선택하여 호출할 수 있는 도구(Tool) 모음."""

    def __init__(self, llm: LLMClient, rag: LearningResourceRAG):
        self.llm = llm
        self.rag = rag

    def analyze_jd(self, jd_text: str) -> Dict[str, Any]:
        """Tool 1: 채용 공고(JD)를 분석하여 직무 요약 및 필수/우대 역량을 추출합니다."""
        cleaned_jd = clean_text(jd_text)
        system_prompt = (
            "당신은 IT 채용 공고 분석 전문가입니다. 주어진 채용 공고에서 JSON 형식으로만 응답하세요.\n"
            "키: role(문자열), required_skills(문자열 리스트), preferred_skills(문자열 리스트), summary(문자열)"
        )
        llm_res = self.llm.generate_json(system_prompt, f"채용 공고:\n{cleaned_jd}")
        if llm_res and "required_skills" in llm_res:
            return llm_res

        lower_jd = cleaned_jd.lower()
        found_skills = [s for s in KNOWN_SKILLS if s.lower() in lower_jd]
        if not found_skills:
            found_skills = list(dict.fromkeys(tokenize_keywords(cleaned_jd)))[:6]

        split_idx = max(1, len(found_skills) // 2 + 1)
        first_line = cleaned_jd.splitlines()[0] if cleaned_jd else "소프트웨어/AI 엔지니어"
        return {
            "role": first_line.replace("[모집 분야]", "").strip(),
            "required_skills": found_skills[:split_idx],
            "preferred_skills": found_skills[split_idx:],
            "summary": "채용 공고의 핵심 직무 요구사항과 기술 스택을 추출했습니다.",
        }

    def analyze_gap(self, jd_analysis: Dict[str, Any], user_profile: str) -> Dict[str, Any]:
        """Tool 2: 사용자 보유 역량과 공고 요구 역량을 비교하여 역량 갭(Gap)을 분석합니다."""
        cleaned_profile = clean_text(user_profile)
        system_prompt = (
            "당신은 커리어 코치이자 역량 갭 분석 전문가입니다. JSON 형식으로만 응답하세요.\n"
            "키: matched_skills(리스트), missing_required(리스트), missing_preferred(리스트), "
            "match_rate(0~100 정수), analysis_summary(문자열)"
        )
        user_prompt = f"공고 요구 역량: {jd_analysis}\n\n사용자 현재 역량:\n{cleaned_profile}"
        llm_res = self.llm.generate_json(system_prompt, user_prompt)
        if llm_res and "missing_required" in llm_res:
            return llm_res

        profile_lower = cleaned_profile.lower()
        req = jd_analysis.get("required_skills", [])
        pref = jd_analysis.get("preferred_skills", [])

        matched = [s for s in req + pref if s.lower() in profile_lower]
        missing_req = [s for s in req if s.lower() not in profile_lower]
        missing_pref = [s for s in pref if s.lower() not in profile_lower]

        total = len(req) + len(pref)
        match_rate = int((len(matched) / total) * 100) if total > 0 else 0

        return {
            "matched_skills": matched,
            "missing_required": missing_req,
            "missing_preferred": missing_pref,
            "match_rate": match_rate,
            "analysis_summary": (
                f"전체 요구 역량 {total}개 중 {len(matched)}개를 보유하고 있으며({match_rate}%), "
                f"필수 부족 역량 {len(missing_req)}개에 대한 우선 학습이 필요합니다."
            ),
        }

    def search_learning_rag(self, target_skills: List[str]) -> List[Dict[str, Any]]:
        """Tool 3: RAG Vector Store에서 부족 역량에 맞는 검증된 학습 리소스를 검색합니다."""
        retrieved = []
        seen_ids = set()
        for skill in target_skills:
            hits = self.rag.retrieve(skill, top_k=1)
            for hit in hits:
                if hit["id"] not in seen_ids:
                    seen_ids.add(hit["id"])
                    retrieved.append(hit)
        return retrieved

    def build_roadmap(
        self, jd_analysis: Dict[str, Any], gap_analysis: Dict[str, Any], rag_docs: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Tool 4: 갭 분석 결과와 RAG 검색 자료를 결합하여 주차별 학습 로드맵을 생성합니다."""
        target_skills = (
            gap_analysis.get("missing_required", [])
            + gap_analysis.get("missing_preferred", [])
        )
        system_prompt = (
            "당신은 시니어 테크니컬 멘토입니다. RAG로 검색된 검증된 학습 자료를 바탕으로 "
            "주차별 학습 로드맵을 JSON으로 작성하세요.\n"
            "키: total_weeks(정수), weekly_plan(리스트: 각 항목은 week, focus_skill, goal, resources 리스트, practice_project 포함)"
        )
        user_prompt = (
            f"목표 직무: {jd_analysis.get('role')}\n"
            f"부족 역량(우선순위 순): {target_skills}\n"
            f"RAG 검색 학습 자료:\n{rag_docs}"
        )
        llm_res = self.llm.generate_json(system_prompt, user_prompt)
        if llm_res and "weekly_plan" in llm_res:
            llm_res["rag_sources_used"] = [d["skill"] for d in rag_docs]
            return llm_res

        weekly_plan = []
        for idx, doc in enumerate(rag_docs, start=1):
            weekly_plan.append({
                "week": f"{idx}주차",
                "focus_skill": doc["skill"],
                "goal": doc["description"],
                "resources": doc["resources"],
                "estimated_hours": doc.get("estimated_hours", 15),
                "similarity_score": doc.get("similarity_score", 0.0),
            })

        if not weekly_plan:
            weekly_plan.append({
                "week": "1주차",
                "focus_skill": "포트폴리오 프로젝트 고도화",
                "goal": "보유 역량을 결합한 실전 프로젝트 구현 및 GitHub 문서화",
                "resources": ["기존 프로젝트 리팩토링 및 README/아키텍처 다이어그램 작성"],
                "estimated_hours": 15,
                "similarity_score": 1.0,
            })

        return {
            "total_weeks": len(weekly_plan),
            "weekly_plan": weekly_plan,
            "rag_sources_used": [d["skill"] for d in rag_docs],
        }

    def generate_interview_guide(
        self, jd_analysis: Dict[str, Any], gap_analysis: Dict[str, Any], user_profile: str
    ) -> List[Dict[str, Any]]:
        """Tool 5: 공고 요구사항과 지원자 이력/부족 역량을 바탕으로 맞춤형 면접 예상 질문과 답변 가이드를 생성합니다."""
        system_prompt = (
            "당신은 IT 기술 면접관이자 커리어 코치입니다. JSON 형식으로만 응답하세요.\n"
            "키: questions (리스트: 각 항목은 category(문자열), question(문자열), intent(질문 의도), answer_tip(핵심 답변 가이드) 포함, 총 4~5개)"
        )
        user_prompt = (
            f"목표 직무: {jd_analysis.get('role')}\n"
            f"필수 역량: {jd_analysis.get('required_skills')}\n"
            f"부족 역량: {gap_analysis.get('missing_required')}\n"
            f"지원자 이력:\n{clean_text(user_profile)}"
        )
        llm_res = self.llm.generate_json(system_prompt, user_prompt)
        if llm_res and isinstance(llm_res.get("questions"), list):
            return llm_res["questions"]

        # Fallback: 기본 면접 질문 생성
        role = jd_analysis.get("role", "해당 직무")
        missing = gap_analysis.get("missing_required", [])
        missing_str = ", ".join(missing[:2]) if missing else "핵심 기술"
        return [
            {
                "category": "직무 적합성",
                "question": f"{role} 포지션에 지원한 이유와 본인의 강점은 무엇인가요?",
                "intent": "직무 이해도와 지원자의 핵심 역량 확인",
                "answer_tip": "보유한 프로젝트 경험을 공고의 주요 업무와 연결해 구체적인 성과 위주로 답변하세요.",
            },
            {
                "category": "기술 역량",
                "question": f"공고에서 요구하는 {missing_str} 관련 경험이 부족한데, 어떻게 보완할 계획인가요?",
                "intent": "부족한 기술에 대한 학습 의지와 문제 해결력 확인",
                "answer_tip": "현재 학습 중인 계획과 기존에 유사한 기술을 빠르게 습득했던 사례를 함께 제시하세요.",
            },
            {
                "category": "문제 해결",
                "question": "프로젝트를 진행하면서 가장 어려웠던 기술적 문제와 해결 과정을 설명해 주세요.",
                "intent": "실무에서의 트러블슈팅 능력과 협업 태도 검증",
                "answer_tip": "상황-원인 분석-해결 방법-결과(STAR 기법) 순서로 논리적으로 설명하세요.",
            },
        ]


class CareerRoadmapOrchestrator:
    """ReAct(Thought → Action → Observation) 루프 기반으로 도구를 자율 호출하는 Agentic AI."""

    def __init__(self, api_key: str | None = None):
        self.llm = LLMClient(api_key=api_key)
        self.rag = LearningResourceRAG()
        self.tools = CareerAgentTools(self.llm, self.rag)
        self.tool_registry: Dict[str, Callable[..., Any]] = {
            "analyze_jd": self.tools.analyze_jd,
            "analyze_gap": self.tools.analyze_gap,
            "search_learning_rag": self.tools.search_learning_rag,
            "build_roadmap": self.tools.build_roadmap,
            "generate_interview_guide": self.tools.generate_interview_guide,
        }

    def run(self, jd_text: str, user_profile: str) -> AgentResult:
        mode = "Gemini Agent + RAG" if self.llm.use_live_api else "ReAct Local Agent + RAG (API Key 미설정)"
        logs: List[str] = [f"[System] 실행 모드: {mode}"]

        # 에이전트 상태(Memory / Observation 누적)
        state: Dict[str, Any] = {
            "jd_analysis": None,
            "gap_analysis": None,
            "rag_docs": None,
            "roadmap": None,
            "interview_guide": None,
        }

        # ReAct 추론 루프 (Thought -> Action -> Observation)
        max_steps = 7
        for step in range(1, max_steps + 1):
            if state["jd_analysis"] is None:
                logs.append(f"[Step {step} | Thought] 채용 공고에서 요구 역량을 파악해야 한다.")
                logs.append(f"[Step {step} | Action] Tool 호출 -> analyze_jd()")
                state["jd_analysis"] = self.tool_registry["analyze_jd"](jd_text)
                logs.append(
                    f"[Step {step} | Observation] 필수 역량 {len(state['jd_analysis'].get('required_skills', []))}개, "
                    f"우대 역량 {len(state['jd_analysis'].get('preferred_skills', []))}개 추출 완료."
                )
            elif state["gap_analysis"] is None:
                logs.append(f"[Step {step} | Thought] 공고 역량과 사용자 이력을 비교해 부족한 역량을 찾아야 한다.")
                logs.append(f"[Step {step} | Action] Tool 호출 -> analyze_gap()")
                state["gap_analysis"] = self.tool_registry["analyze_gap"](state["jd_analysis"], user_profile)
                logs.append(
                    f"[Step {step} | Observation] 역량 일치율 {state['gap_analysis'].get('match_rate', 0)}% 확인."
                )
            elif state["rag_docs"] is None:
                target_skills = (
                    state["gap_analysis"].get("missing_required", [])
                    + state["gap_analysis"].get("missing_preferred", [])
                )
                logs.append(f"[Step {step} | Thought] 부족 역량({len(target_skills)}개)을 채울 학습 자료를 RAG에서 검색하자.")
                logs.append(f"[Step {step} | Action] Tool 호출 -> search_learning_rag()")
                state["rag_docs"] = self.tool_registry["search_learning_rag"](target_skills)
                logs.append(f"[Step {step} | Observation] RAG에서 {len(state['rag_docs'])}개의 학습 리소스 검색 완료.")
            elif state["roadmap"] is None:
                logs.append(f"[Step {step} | Thought] 수집된 갭 분석과 학습 자료를 바탕으로 최종 로드맵을 수립하자.")
                logs.append(f"[Step {step} | Action] Tool 호출 -> build_roadmap()")
                state["roadmap"] = self.tool_registry["build_roadmap"](
                    state["jd_analysis"], state["gap_analysis"], state["rag_docs"]
                )
                logs.append(
                    f"[Step {step} | Observation] 총 {state['roadmap'].get('total_weeks', 0)}주 학습 로드맵 생성 완료."
                )
            elif state["interview_guide"] is None:
                logs.append(f"[Step {step} | Thought] 지원자 맞춤형 면접 예상 질문과 답변 가이드를 준비하자.")
                logs.append(f"[Step {step} | Action] Tool 호출 -> generate_interview_guide()")
                state["interview_guide"] = self.tool_registry["generate_interview_guide"](
                    state["jd_analysis"], state["gap_analysis"], user_profile
                )
                logs.append(
                    f"[Step {step} | Observation] 면접 예상 질문 {len(state['interview_guide'])}개 생성 완료."
                )
                logs.append("[Agent] 목표 달성 완료! 최종 결과를 반환합니다.")
                break

        return AgentResult(
            mode=mode,
            jd_analysis=state["jd_analysis"] or {},
            gap_analysis=state["gap_analysis"] or {},
            roadmap=state["roadmap"] or {},
            interview_guide=state["interview_guide"] or [],
            logs=logs,
        )
