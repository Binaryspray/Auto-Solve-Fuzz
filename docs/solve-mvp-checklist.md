# Solve MVP 체크리스트

## 현재 상태

이미 되어 있는 것:

- `RR.json -> Solve -> SR.json` 전체 흐름 정의 완료
- `Policy Context`, `Policy Enforcer`, `Coverage Controller` 구현 완료
- `Codex CLI` 어댑터 골격 존재
- `raw_http_runner`는 실제 실행 가능한 첫 번째 도구로 구현됨
- `SR.json`은 `vulnerabilities` 배열 구조를 지원하도록 변경됨

아직 부족한 것:

- Codex 프롬프트 입출력 계약이 완전히 고정되지 않음
- 대부분의 도구 어댑터는 아직 placeholder 상태
- 응답 비교 분석이 약함
- 인증/세션 분석이 약함
- end-to-end 런타임 검증이 아직 완료되지 않음

## 오늘 가장 먼저 할 일

목표가 `Solve를 최대한 빨리 실제처럼 돌리는 것`이라면 순서는 이게 좋아.

1. Codex CLI 입력/출력 계약 고정
2. 응답 차이 분석 강화
3. 인증 기반 비교 추가
4. 안전한 카테고리 하나로 end-to-end 실행
5. 이후 Burp나 브라우저 자동화 같은 무거운 도구 연결

## 우선순위 체크리스트

### P0. 계약 먼저 고정하기

- [ ] Solve에서 실제로 사용할 `RR.json` 필드 확정
- [ ] 최종 `SR.json` 출력 필드 확정
- [ ] `plan()` JSON 계약 고정
- [ ] `analyze()` JSON 계약 고정
- [ ] 각각 최소 예시 1개 문서화

왜 먼저 해야 하나:

- 이후 모든 구현이 AI 입출력 형식에 의존하기 때문

### P1. Codex CLI를 안정화하기

- [ ] 로컬 Codex CLI 실제 명령 형식 확인
- [ ] 실제 CLI 문법이 다르면 `solve/agents/codex_cli.py` 수정
- [ ] plan 프롬프트에서 “JSON만 반환”을 더 강하게 요구
- [ ] analyze 프롬프트에서도 “JSON만 반환” 강제
- [ ] 깨진 JSON, 불완전 JSON 대응 로직 보강

대상 파일:

- `solve/agents/codex_cli.py`
- `solve/util/json_extract.py`

### P2. Response Diff Analyzer 구현

- [ ] baseline 대비 status code 비교
- [ ] content-type 비교
- [ ] body 길이 비교
- [ ] 정규화된 body 구조 비교
- [ ] 새로운 에러 시그니처 탐지
- [ ] 안정적인 evidence signal 생성

추천 signal 예시:

- `status_code_delta`
- `response_shape_delta`
- `response_length_delta`
- `header_delta`
- `new_error_pattern`
- `auth_behavior_delta`

대상 파일:

- `solve/tools/placeholders.py`
- 또는 별도 파일 `solve/tools/response_diff.py`

### P3. Token / Auth Inspector 구현

- [ ] baseline 요청의 인증 헤더/토큰 확인
- [ ] 인증 컨텍스트 누락/변경 탐지
- [ ] 서로 다른 세션 가정 비교 지원
- [ ] IDOR / auth bypass용 auth signal 생성

추천 signal 예시:

- `auth_context_missing`
- `auth_context_changed`
- `permission_behavior_delta`
- `token_claim_mismatch`

대상 파일:

- `solve/tools/placeholders.py`
- 또는 별도 파일 `solve/tools/auth_inspector.py`

### P4. 도구 실행 루프 보강

- [ ] 한 plan에서 여러 probe 실행 가능하게 확장
- [ ] loop별 observation 보존
- [ ] 이후 보고서 생성에 충분한 구조화 결과 유지
- [ ] 모든 probe가 실행 전에 Policy Enforcer를 통과하도록 보장

대상 파일:

- `solve/runner/solve_runner.py`
- `solve/models/observation.py`
- `solve/models/plan.py`

### P5. 안전한 카테고리부터 검증

처음에는 상대적으로 안전한 카테고리부터 돌리는 게 좋아.

- [ ] `exposure`
- [ ] `secret`
- [ ] `tech_exposure`
- [ ] 읽기 위주 `IDOR`

초기 자동 실행을 피해야 하는 것:

- [ ] `ssrf_candidate`
- [ ] `upload_candidate`
- [ ] `takeover`

## 추천 구현 순서

### 트랙 1. 일단 돌아가게 만들기

1. Codex CLI 계약 고정
2. 실제 RR 샘플 1개로 vulnerability 1건 만들어보기
3. Solve 실행 결과로 SR 출력 예시 1개 만들기

### 트랙 2. 유의미하게 만들기

1. Response Diff Analyzer
2. Token/Auth Inspector
3. Coverage signal 정교화

### 트랙 3. 확장하기

1. Burp adapter
2. Browser automation
3. Template scanner 연동

## 지금 가장 좋은 다음 작업

오늘 하나만 구현한다면:

`Response Diff Analyzer를 구현해서 AI Analyzer와 Coverage Controller에 안정적인 evidence signal을 공급하기`

이유:

- 거의 모든 취약점 카테고리에 바로 도움 됨
- GUI 도구 없이도 먼저 구현 가능
- `SR.json` 결과 품질이 눈에 띄게 좋아짐

## 최소 완료 기준

Solve MVP를 “쓸 수 있다”고 보려면 아래가 만족되어야 함:

- [ ] 실제 샘플 `RR.json`을 읽을 수 있다
- [ ] Codex CLI가 유효한 `plan/analyze` JSON을 반환한다
- [ ] 적어도 하나의 실제 도구가 실행된다
- [ ] Response Diff Analyzer가 의미 있는 signal을 만든다
- [ ] 정책이 위험한 probe를 막는다
- [ ] coverage가 규칙 기반으로 continue/stop을 결정한다
- [ ] `SR.json`에 실제 vulnerability 항목이 최소 1개 생성된다
