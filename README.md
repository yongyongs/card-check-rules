# card-check-rules

카드체크(CardCheck) 앱이 읽는 **공개 카드 목록 · 규칙** 저장소입니다.
앱은 이 저장소의 `cards.json`을 **읽기 전용(HTTPS GET)** 으로만 가져오고, GitHub 토큰 같은
인증 정보는 앱에 넣지 않습니다.

```
https://raw.githubusercontent.com/yongyongs/card-check-rules/main/cards.json
```

## 이 저장소에 들어가는 것

`cards.json`에는 누구에게나 공개된 카드 상품 정보만 담습니다.

| 필드 | 뜻 |
| --- | --- |
| `id` | 카드 고유 ID (영소문자·숫자·하이픈) |
| `brand` | 카드사 표시 이름 (예: 현대카드, KB국민) |
| `name` | 카드 상품 이름 |
| `short` | 앱에서 짧게 보여 줄 이름 |
| `cancelRule` | 취소 차감 기준 — `approvalMonth`(원 승인월 차감: 현대·신한) / `cancelMonth`(취소 접수월 차감) |
| `tiers` | 공개된 실적 구간 `{ amt, benefit }` 목록. 실적 조건이 없는 카드는 빈 배열 |
| `fuel` | 주유 할인 `{ grade, perL }` — `grade`는 `none`/`gasoline`/`diesel`/`premium`/`lpg` |
| `note` | 공개 혜택 한 줄 설명 |
| `keywords` | 카드 검색용 공개 키워드 |
| `exclusions` | (선택) 공개된 실적 제외 항목 |
| `recommend` | (선택) 월초 추천 카드 계산용 공개 예시 데이터 `{ match, tags, fee, require, cap, rates }` |

## 이 저장소에 절대 들어가지 않는 것

**개인 데이터는 한 글자도 넣지 않습니다.** 아래 항목이 보이면 PR은 거절됩니다.

- 개인의 결제 내역·가맹점·사용 금액
- 사용자가 가진 카드의 **뒷자리 4자리**, 별칭, 카드 식별 번호
- 잔액·계좌·포인트 잔액 같은 계정 정보
- 개인 메모, 문의 내용, 알림 원문
- HTML 태그(`<`, `>`)·스크립트·URL·제어문자

검증 스크립트(`scripts/validate.py`)가 스키마뿐 아니라 이 규칙(태그·URL·스킴·단독 4자리 숫자)도
자동으로 검사합니다.

## 구조

```
cards.json                      공개 카드 카탈로그 (앱이 읽는 파일)
schema.json                     cards.json 의 JSON Schema (draft 2020-12)
scripts/validate.py             스키마 + 공개 데이터 안전 검사
.github/workflows/validate-cards.yml   push·PR 때 자동 검증
```

## app 이 읽는 방식

1. 앱은 위 고정 URL로 `HTTPS GET`만 하고, 5초 안에 응답이 없으면 포기합니다.
2. 응답은 **앱 안에서 엄격하게 검증**한 뒤에만 받아들입니다.
   - `schemaVersion === 1`, `version`, `updatedAt`, `cards` 배열 개수/길이 제한
   - 각 카드의 필수 필드·타입·범위, 허용된 `cancelRule` 값
   - 문자열 안의 `<`, `>`, 제어문자, URL·스크립트 스킴 거부
   - 검증을 하나라도 통과하지 못하면 응답 전체를 버리고 앱에 내장된 목록을 씁니다.
3. 검증을 통과한 목록은 기기에 캐시되고, 오프라인·오류·검증 실패 시에는 조용히 내장 목록으로
   되돌아갑니다.
4. 앱은 받은 문자열을 모두 이스케이프해서 표시합니다(HTML로 해석하지 않음).

## 기여 방법 (PR만 받습니다)

- `main` 브랜치에는 **Pull Request만** 머지합니다. 직접 push는 하지 않습니다.
- PR을 열면 `validate-cards` GitHub Action이 `python scripts/validate.py`를 실행하고,
  통과해야 머지할 수 있습니다.
- 카드를 추가·수정할 때:
  1. `cards.json`의 `cards`에 항목을 추가하거나 고칩니다.
  2. `version`을 올리고(예: `1.0.0` → `1.1.0`), `updatedAt`을 오늘 날짜(`YYYY-MM-DD`)로 바꿉니다.
  3. 개인 데이터(결제 내역·뒷자리·금액·메모·계좌)가 없는지 확인합니다.
  4. PR을 만들고 Action이 초록불인지 확인합니다.

## 업데이트 반영 흐름

1. PR 머지 → `main`의 `cards.json` 갱신
2. 앱의 **카드 추가** 화면 또는 `☰` 드로어의 **카드 목록 업데이트**에서 `↻ 새로고침`
   (또는 앱을 새로 열 때 자동으로 최신 목록을 확인)
3. 앱은 새 `version`을 받아 카드 검색·기본값·취소 차감 기준에 반영합니다.
   이미 저장된 사용자 카드의 실적·내역은 건드리지 않습니다.

## 참고

- 혜택·실적 조건은 공개 정보를 바탕으로 한 **참고용 예시**입니다. 실제 약관·발급 조건은
  각 카드사 공시를 확인하세요.
- 카드 이름·상표는 각 카드사의 자산이며, 이 저장소는 카드체크 앱의 카드 검색·기본값 제공 목적으로만
  사용합니다.
