"""CLI 실행 진입점: 터미널에서 Multi-Agent 역량 분석 및 학습 로드맵 생성기를 실행합니다."""

import json
from src.agents import CareerRoadmapOrchestrator
from src.data.sample_jds import SAMPLE_JDS, SAMPLE_USER_PROFILE


def main():
    print("=" * 60)
    print("  채용 공고 기반 역량 분석 및 학습 로드맵 생성기 (CLI)")
    print("=" * 60)

    sample_title = list(SAMPLE_JDS.keys())[0]
    jd_text = SAMPLE_JDS[sample_title]
    user_profile = SAMPLE_USER_PROFILE

    print(f"\n[샘플 공고 선택]: {sample_title}\n")
    orchestrator = CareerRoadmapOrchestrator()
    result = orchestrator.run(jd_text=jd_text, user_profile=user_profile)

    for log in result.logs:
        print(log)

    print("\n--- 1. 채용 공고 분석 결과 (JD Analyzer) ---")
    print(json.dumps(result.jd_analysis, ensure_ascii=False, indent=2))

    print("\n--- 2. 역량 갭 분석 결과 (Gap Analyzer) ---")
    print(json.dumps(result.gap_analysis, ensure_ascii=False, indent=2))

    print("\n--- 3. 맞춤형 학습 로드맵 (Roadmap Generator + RAG) ---")
    print(json.dumps(result.roadmap, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

