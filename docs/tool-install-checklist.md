# Solve Tool Install Checklist

## 목적

`Solve`는 AI가 `RR.json`을 읽고 계획을 세운 뒤, 여러 보안 도구를 호출해서 관찰 결과를 만들고 `SR.json`으로 저장한다.

그래서 구현 순서는 보통 아래와 같다.

1. 도구 선정
2. 로컬 설치
3. 어댑터 연결
4. 정책 허용 범위 점검
5. 실제 AP 기준 실행 검증

## 1차 필수 도구

| 도구 | 역할 | Solve 내부 이름 | 현재 상태 |
|---|---|---|---|
| Codex CLI | AI 계획/분석 백엔드 | `codex` backend | 인터페이스 연결됨 |
| Raw HTTP 실행기 | baseline replay, status/body 차이 확인 | `raw_http_runner` | 구현됨 |
| Burp Suite | HTTP 재실행, 수동/반자동 변형, 세션 흐름 확인 | `burp_adapter`, `burp_replay` | placeholder |
| Browser Automation | 로그인/리디렉션/UI 흐름 확인 | `browser_runner`, `browser_automation` | placeholder |
| Template Scanner | 알려진 패턴/노출 점검 | `template_scanner` | placeholder |
| Response Diff Analyzer | 응답 차이 정리 | `response_diff`, `session_diff_runner` | placeholder |
| Token / Auth Inspector | 세션, JWT, 인증 컨텍스트 비교 | `auth_inspector`, `token_auth_inspector` | placeholder |
| Schema / Surface Explorer | API/GraphQL 표면 탐색 | `surface_explorer`, `schema_surface_explorer` | placeholder |

## 있으면 좋은 보조 도구

| 도구 | 용도 | 비고 |
|---|---|---|
| Playwright | 브라우저 자동화 | `browser_runner` 구현 시 추천 |
| httpx | 빠른 HTTP 상태/헤더 확인 | `raw_http_runner` 보조 용도 |
| nuclei | 템플릿 기반 점검 | `template_scanner` 연결 시 추천 |
| ffuf | path/param fuzzing | 고위험도 아닌 저강도 탐색용 |
| mitmproxy | 프록시/수정/리플레이 | Burp 대체 또는 보조 |
| jq | JSON 응답 정규화 | diff/analyze 보조 |
| curl | 단순 baseline 재현 | 수동 검증용 |

## 추천 설치 우선순위

1. `Codex CLI`
2. `Burp Suite`
3. `Playwright`
4. `httpx`
5. `nuclei`
6. `ffuf`
7. `mitmproxy`

## 현재 코드 기준 구현 상태

### 구현 완료

- `codex` backend adapter
- `claude` backend adapter
- `mock` backend adapter
- `policy context`
- `policy enforcer`
- `coverage controller`
- `verifier`
- `raw_http_runner`
- `SR.json writer`

### 아직 placeholder

- `burp_adapter`
- `browser_runner`
- `template_scanner`
- `response_diff`
- `auth_inspector`
- `surface_explorer`

## 도구 연결 체크 포인트

### Codex CLI

- 실제 명령어 형식 확인
- 프롬프트 입력 방식 확인
- JSON only 출력이 가능한지 확인
- timeout / retry 정책 정리

### Burp Suite

- Burp를 수동 사용만 할지, extender/API/automation으로 연결할지 결정
- replay 단위와 mutation 단위 분리
- session/cookie 재사용 정책 반영

### Browser Automation

- 로그인 세션 재사용 여부
- redirect/callback 검사 범위
- headless 허용 여부

### Template Scanner

- 어떤 템플릿만 허용할지 정책화
- 파괴적/상태변경 템플릿 제외

### Response Diff Analyzer

- status code delta
- header delta
- body field delta
- auth behavior delta

## 구현 권장 순서

1. `Codex CLI` 실연결
2. `raw_http_runner`로 baseline probe 검증
3. `response_diff` 구현
4. `auth_inspector` 구현
5. `burp_adapter` 구현
6. `browser_runner` 구현
7. `template_scanner` / `surface_explorer` 구현

## 현재 실행 예시

```bash
python -m solve --rr sample/RR.json --policy configs/policy.yaml --out sample/SR.json --backend codex
```

실행 전 조건:

- `sample/RR.json`에 실제 attack point가 들어 있어야 함
- `Codex CLI`가 로컬에서 동작해야 함
- 정책상 막히는 category는 자동 실행되지 않음

