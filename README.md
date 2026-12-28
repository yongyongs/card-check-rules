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

## 수록 범위 (v1.1.0 · 2026-12-28)

2023~2026년에 출시·판매되었거나 최근까지 널리 쓰인 국내 신용·체크카드 **100종**을 담았습니다.
최근 3년 안에 신규 발급이 중단된 인기 단종 카드도 포함하며, 해당 카드는 `note` 끝에 `(단종)`으로 표시합니다(단종 10종).

| 카드사 | 취소 차감 `cancelRule` | 카드 수 |
| --- | --- | --- |
| 신한카드 | `approvalMonth` | 15 |
| KB국민 | `cancelMonth` | 13 |
| 삼성카드 | `cancelMonth` | 11 |
| 현대카드 | `approvalMonth` | 15 |
| 롯데카드 | `cancelMonth` | 10 |
| 하나카드 | `cancelMonth` | 10 |
| 우리카드 | `cancelMonth` | 9 |
| NH농협 | `cancelMonth` | 8 |
| BC바로 | `cancelMonth` | 4 |
| IBK기업 | `cancelMonth` | 2 |
| 카카오뱅크 · 케이뱅크 · 토스뱅크 | `cancelMonth` | 각 1 |

- 단종 표시 카드: 신한카드 더모아(The More), Deep Dream, Deep Dream Platinum+, Hi-Point / KB국민 탄탄대로 올쇼핑 티타늄카드 / 현대카드ZERO Edition2(할인형·포인트형), 현대카드Z family, 현대카드Z work, 네이버 현대카드 Edition2
- `tiers`는 공개된 전월실적 구간(원 단위 `amt`)이며, 월 혜택 한도가 선택형·이용 패턴에 따라 달라지는 카드는 `benefit`을 `0`으로 두었습니다. 실적 조건이 없는 무실적 카드는 `tiers: []`입니다.
- `exclusions`는 각 카드사 공식 상품 페이지·상품설명서에 공통으로 기재된 실적 제외 항목을 요약한 것입니다.

## 데이터 출처와 정확도

- 카드고릴라(CardGorilla) 공개 카드 상세 요약(전월실적·주요 혜택·연회비)을 2026-12-28 기준으로 수집했습니다.
- 주요 카드는 카드사 공식 상품 페이지·공지로 교차 확인했습니다(신한카드 Mr.Life·Deep Dream·Deep Dream Platinum+·Point Plan+·Discount Plan+·Hi-Point Plan+·Simple Plan+, KB국민 LG U+ 심플라이트, 삼성카드 4 V4·2 V4 발급 중단 안내, 현대카드 ZERO Edition2·Z family·Z work·네이버 현대카드 Edition2 발급 종료 안내, 하나카드 원더카드 2.0·트래블로그·MOVING, 롯데카드 LOCA 시리즈, 우리카드 카드의정석2, NH농협 올바른·zgm 시리즈, 토스뱅크 체크카드 등).
- CARD PICK의 카드사 공식 요약을 실적 구간·발급 상태·제외 항목 교차 확인에 사용했습니다.
- 금액·구간·혜택은 공개 시점 기준 요약이며, 카드사 사정으로 변경될 수 있습니다. **실제 청구·인정 여부는 카드사 공식 약관 기준 최종 확인 권장**합니다.
- 발급 중단 여부를 확인하지 못한 카드는 `(단종)`을 표시하지 않았습니다(예: 삼성카드 2 V4·4 V4는 발급 중단은 공식 확인되나 전월실적 근거를 확인하지 못해 목록에서 제외).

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
