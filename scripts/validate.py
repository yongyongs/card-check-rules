#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cards.json 검증 — JSON Schema + 공개 데이터 안전 규칙.

개인 데이터가 절대 섞이지 않도록 다음을 막는다:
- HTML 태그/스크립트 문자(<, >), 제어문자
- URL(://, www.), javascript:/vbscript:/data: 스킴
- 글자 필드 안의 단독 4자리 숫자(카드 뒷자리일 수 있음)
- 중복 id·중복 이름, 정렬되지 않은 실적 구간
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALLOWED_RATES = {"cafe", "fuel", "mart", "food", "move", "car", "fin", "shop"}
CARD_KEYS = {"id", "brand", "name", "short", "cancelRule", "tiers", "fuel", "note",
             "keywords", "exclusions", "recommend"}
REC_KEYS = {"match", "tags", "fee", "require", "cap", "rates"}
SCHEME_RE = re.compile(r"(javascript|vbscript|data)\s*:", re.I)
FOUR_DIGITS_RE = re.compile(r"(?<![0-9,])[0-9]{4}(?![0-9,])")
CTRL_RE = re.compile(r"[\u0000-\u001f\u007f]")


def collect_strings(node, path, out):
    if isinstance(node, str):
        out.append((path, node))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            collect_strings(v, "%s[%d]" % (path, i), out)
    elif isinstance(node, dict):
        for k, v in node.items():
            collect_strings(v, "%s.%s" % (path, k), out)


def check_schema(cards_doc, schema_doc, errors):
    try:
        import jsonschema
        from jsonschema import Draft202012Validator
    except Exception as exc:  # pragma: no cover
        errors.append("jsonschema 패키지를 불러오지 못했습니다: %s" % exc)
        return
    validator = Draft202012Validator(schema_doc)
    for err in sorted(validator.iter_errors(cards_doc), key=lambda e: list(e.absolute_path)):
        loc = "/".join(str(p) for p in err.absolute_path) or "$"
        errors.append("schema: %s — %s" % (loc, err.message))


def check_semantics(cards_doc, errors):
    if not isinstance(cards_doc, dict):
        errors.append("최상위 값이 객체가 아닙니다")
        return
    cards = cards_doc.get("cards")
    if not isinstance(cards, list):
        errors.append("cards 가 배열이 아닙니다")
        return

    # 1) 모든 문자열 필드의 안전 검사 (공개 카탈로그에 HTML/URL/제어문자 금지)
    strings = []
    collect_strings(cards, "cards", strings)
    for path, s in strings:
        if "<" in s or ">" in s:
            errors.append("%s: '<' 또는 '>' 문자가 있습니다" % path)
        if CTRL_RE.search(s):
            errors.append("%s: 제어문자가 있습니다" % path)
        if "://" in s or "www." in s.lower() or "http" in s.lower():
            errors.append("%s: URL 처럼 보이는 값이 있습니다" % path)
        if SCHEME_RE.search(s):
            errors.append("%s: 스크립트/데이터 스킴이 있습니다" % path)
        # 카드 이름/혜택 문구에는 4자리 단독 숫자가 없어야 한다(카드 뒷자리 방지).
        # id(영소문자·숫자·하이픈 슬러그)만 예외다.
        is_id = path.endswith("].id")
        if not is_id and FOUR_DIGITS_RE.search(s):
            errors.append("%s: 단독 4자리 숫자가 있습니다 (%r)" % (path, s))

    seen_ids = set()
    seen_names = set()
    for i, c in enumerate(cards):
        if not isinstance(c, dict):
            continue
        where = "cards[%d]" % i
        extra = set(c.keys()) - CARD_KEYS
        if extra:
            errors.append("%s: 알 수 없는 필드 %s" % (where, sorted(extra)))
        cid = c.get("id")
        if isinstance(cid, str):
            if cid in seen_ids:
                errors.append("%s: id 중복 %s" % (where, cid))
            seen_ids.add(cid)
        name = c.get("name")
        if isinstance(name, str):
            if name in seen_names:
                errors.append("%s: 카드 이름 중복 %s" % (where, name))
            seen_names.add(name)

        tiers = c.get("tiers")
        if isinstance(tiers, list) and tiers:
            last = -1
            for j, t in enumerate(tiers):
                if not isinstance(t, dict):
                    continue
                amt = t.get("amt")
                ben = t.get("benefit")
                if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
                    errors.append("%s.tiers[%d]: amt 는 1 이상 정수여야 합니다" % (where, j))
                elif amt <= last:
                    errors.append("%s.tiers[%d]: 구간 금액이 오름차순이 아닙니다" % (where, j))
                if isinstance(amt, int) and amt > 0:
                    last = amt
                if not isinstance(ben, int) or isinstance(ben, bool) or ben < 0:
                    errors.append("%s.tiers[%d]: benefit 이 0 이상 정수가 아닙니다" % (where, j))

        rec = c.get("recommend")
        if isinstance(rec, dict):
            extra = set(rec.keys()) - REC_KEYS
            if extra:
                errors.append("%s.recommend: 알 수 없는 필드 %s" % (where, sorted(extra)))
            rates = rec.get("rates")
            if isinstance(rates, dict):
                for k, v in rates.items():
                    if k not in ALLOWED_RATES:
                        errors.append("%s.recommend.rates: 알 수 없는 카테고리 %s" % (where, k))
                    if not isinstance(v, (int, float)) or isinstance(v, bool) or not (0 <= v <= 0.5):
                        errors.append("%s.recommend.rates.%s: 0~0.5 사이 숫자가 아닙니다" % (where, k))

        rule = c.get("cancelRule")
        if rule not in ("approvalMonth", "cancelMonth"):
            errors.append("%s: cancelRule 값이 올바르지 않습니다 (%r)" % (where, rule))


def main():
    cards_path = os.path.join(ROOT, "cards.json")
    schema_path = os.path.join(ROOT, "schema.json")
    errors = []
    try:
        with open(cards_path, encoding="utf-8") as f:
            cards_doc = json.load(f)
    except Exception as exc:
        print("FAIL: cards.json 을 읽지 못했습니다: %s" % exc)
        return 1
    with open(schema_path, encoding="utf-8") as f:
        schema_doc = json.load(f)

    check_schema(cards_doc, schema_doc, errors)
    check_semantics(cards_doc, errors)

    # 엄격한 JSON 직렬화(중복 키 없음) 확인
    def no_dup_pairs(pairs):
        d = {}
        for k, v in pairs:
            if k in d:
                raise ValueError("중복 키: %s" % k)
            d[k] = v
        return d

    try:
        with open(cards_path, encoding="utf-8") as f:
            json.load(f, object_pairs_hook=no_dup_pairs)
    except Exception as exc:
        errors.append(str(exc))

    if errors:
        print("FAIL — %d개 문제" % len(errors))
        for e in errors:
            print("  - " + e)
        return 1
    cards = cards_doc.get("cards", [])
    print("OK — schemaVersion=%s version=%s updatedAt=%s cards=%d"
          % (cards_doc.get("schemaVersion"), cards_doc.get("version"),
             cards_doc.get("updatedAt"), len(cards)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
