# 구현 계획 - 하이브리드 커리큘럼 전환 (Hybrid Vibe Model)

기존의 "직무 역할 중심(Job Role Based)" 접근에서 **"기존 교육 흐름 유지 + Vibe Coding 도입(20%)"**의 하이브리드 모델로 커리큘럼을 재구성합니다.

## 목표
- **교육 흐름 유지**: "프로그래밍/분석 -> 머신러닝 -> 딥러닝 -> 프로젝트"의 표준 학습 흐름을 따릅니다.
- **Vibe Context 도입**: 각 모듈의 초반 20%를 할애하여, 문법 암기 전에 AI 도구(Cursor)로 전체 맥락과 프로토타입을 먼저 경험하게 합니다.
- **Deep Dive 강화**: 나머지 80%는 기존 커리큘럼의 기술적 깊이를 유지하여 엔지니어링 역량을 확보합니다.

## 구조 설계
### [Phase 1] AI 프로그래밍 및 데이터 분석 (Foundation)
- **Introduction (20%)**: 자연어 프롬프팅을 통한 데이터 분석 및 시각화 (Cursor Composer 활용)
- **Deep Dive (80%)**: Python, Pandas 고급, SQL 등 데이터 핸들링 심화

### [Phase 2] 머신러닝 및 통계적 모델링 (Core)
- **Introduction (20%)**: AutoML(PyCaret) 및 AI 코딩을 활용한 빠른 베이스라인 모델 구축
- **Deep Dive (80%)**: 알고리즘 수학적 원리, 특성 공학, 하이퍼파라미터 튜닝

### [Phase 3] 딥러닝 및 LLM 어플리케이션 (Advanced)
- **Introduction (20%)**: LLM API 및 Pre-trained 모델을 활용한 챗봇/서비스 프로토타이핑
- **Deep Dive (80%)**: PyTorch, Transformer 아키텍처, RAG/GraphRAG 시스템 엔지니어링

### [Phase 4] 최종 프로젝트 (Final Project)
- **Vibe -> Deep**: 기획 및 MVP 구현(2일) -> 상용화 및 운영 시스템 구축(나머지 기간)
