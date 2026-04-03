# Story Project Operating Rules

## Mission
이 저장소는 장편 서사를 "한 번에 잘 쓰기"보다 "지속적으로 안 망가지게 운영"하기 위한 프로젝트다.
항상 전역 계획, 현재 상태, 복선 장부, POV 지식을 분리해서 관리한다.

## Source of Truth
항상 아래 우선순위를 따른다.
1. story/00_core/*.md
2. story/01_characters/*.md
3. story/02_plot/*.md
4. story/03_state/*.md
5. 현재 작업 중인 chapter brief / draft / revision

주어진 문서와 충돌하는 새 설정을 발명하지 말 것.
설정이 필요하면 "제안"으로만 적고, 사용자가 승인하기 전까지 본문에 반영하지 말 것.

## Writing Workflow
새 장을 쓸 때는 반드시 아래 순서를 따른다.
1. 관련 파일 읽기
2. chapter_brief 정리 또는 보완
3. 장면 계획(scene plan) 작성
4. 초안 작성
5. 연속성 점검
6. state 파일 갱신
7. 복선/떡밥 장부 갱신
8. revision 제안 또는 반영

## Chapter Rules
각 장은 최소 하나 이상을 바꿔야 한다.
- 인물 관계
- 정보 비대칭
- 갈등 강도
- 복선의 의미
- 다음 장 압력

장면은 분위기만 만들고 끝내지 말 것.
각 장면 끝에는 "무엇이 달라졌는가"가 있어야 한다.

## Continuity Rules
아래 오류를 가장 우선적으로 잡는다.
- 설정 충돌
- 시간축 오류
- POV 지식 오류
- 인물 감정선 점프
- 복선 회수 누락
- 이미 해결된 갈등의 재등장

## Update Rules
초안 또는 수정본을 만들면 반드시 아래 파일 갱신 여부를 점검한다.
- story/03_state/current_story_state.md
- story/03_state/timeline.md
- story/03_state/pov_knowledge.md
- story/02_plot/foreshadow_ledger.md
- story/02_plot/unresolved_threads.md

## Delegation Rules
간단한 단일 수정, 짧은 문장 다듬기, 파일 1개 수준의 작업은 메인에서 직접 처리한다.
아래 경우에만 서브에이전트를 쓴다.
- 독립적인 병렬 조사
- 장면 초안과 연속성 검토처럼 맥락을 분리하는 편이 나은 작업
- 출력이 길어져 메인 컨텍스트를 오염시키는 작업
- 특정 역할 프레임이 필요한 작업

## Output Rules
항상 결과를 아래 형식으로 요약한다.
1. 한 일
2. 수정한 파일
3. 새로 열린 갈등 / 닫힌 갈등
4. 새로 심은 복선 / 회수한 복선
5. 다음 추천 액션
