"""
R1 (Experiment E): GEMBA-MQM, ported verbatim.

Source: https://github.com/MicrosoftTranslator/GEMBA
commit a7a7eff8e46998447c6cbf09d06affc8f1b99ab4 (2025-12-15; = main HEAD on
2026-11-27), file gemba/gemba_mqm_utils.py. Licence of the repository:
CC-BY-SA-4.0 (GitHub API `license` field).

  - system message ........ gemba_mqm_utils.py:156
  - user template ......... gemba_mqm_utils.py:160-165
  - few-shot assembly ..... gemba_mqm_utils.py:152-184 (mqm_fewshot)
  - few-shot examples ..... gemba_mqm_utils.py:187-230 (ende 188, encs 203, zhen 217)
  - template order ........ gemba_mqm_utils.py:232 (ende, encs, zhen)
  - scoring ............... gemba_mqm_utils.py:82-149 (parse_mqm_answer)

The strings below are copied byte-for-byte; tests/test_gemba.py loads the
pinned upstream file (third_party/GEMBA_a7a7eff/gemba_mqm_utils.py) and
asserts the assembled message list is identical.

Only R1 additions (R3 plan 2.7; DECISIONS_LOG D-12, D-13):
  - gemba_to_1_5(): p = -GEMBA score; 1 + 4*(1 - min(p,10)/10)
  - gemba_parse_ok(): definition of a parse failure (D-13)
"""
from __future__ import annotations

from collections import defaultdict

SYSTEM_MESSAGE = (
    "You are an annotator for the quality of machine translation. Your task is to identify errors "
    "and assess the quality of the translation."
)

TEMPLATE = """{source_lang} source:
```{source_seg}```
{target_lang} translation:
```{target_seg}```

Based on the source segment and machine translation surrounded with triple backticks, identify error types in the translation and classify them. The categories of errors are: accuracy (addition, mistranslation, omission, untranslated text), fluency (character encoding, grammar, inconsistency, punctuation, register, spelling), style (awkward), terminology (inappropriate for context, inconsistent use), non-translation, other, or no-error.\nEach error is classified as one of three categories: critical, major, and minor. Critical errors inhibit comprehension of the text. Major errors disrupt the flow, but what the text is trying to say is still understandable. Minor errors are technically errors, but do not disrupt the flow or hinder comprehension."""

FEW_SHOTS = {
    "ende": {
            "source_lang": "English",
            "source_seg": "I do apologise about this, we must gain permission from the account holder to discuss an order with another person, I apologise if this was done previously, however, I would not be able to discuss this with yourself without the account holders permission.",
            "target_lang": "German",
            "target_seg": "Ich entschuldige mich dafür, wir müssen die Erlaubnis einholen, um eine Bestellung mit einer anderen Person zu besprechen. Ich entschuldige mich, falls dies zuvor geschehen wäre, aber ohne die Erlaubnis des Kontoinhabers wäre ich nicht in der Lage, dies mit dir involvement.",
            "answer": """Critical:
no-error
Major:
accuracy/mistranslation - "involvement"
accuracy/omission - "the account holder"
Minor:
fluency/grammar - "wäre"
fluency/register - "dir"
""",
        },
    "encs": {
            "source_lang": "English",
            "source_seg": "Talks have resumed in Vienna to try to revive the nuclear pact, with both sides trying to gauge the prospects of success after the latest exchanges in the stop-start negotiations.",
            "target_lang": "Czech",
            "target_seg": "Ve Vídni se ve Vídni obnovily rozhovory o oživení jaderného paktu, přičemž obě partaje se snaží posoudit vyhlídky na úspěch po posledních výměnách v jednáních.",
            "answer": """Critical:
no-error
Major:
accuracy/addition - "ve Vídni"
accuracy/omission - "the stop-start"
Minor:
terminology/inappropriate for context - "partaje"
""",
        },
    "zhen": {
            "source_lang": "Chinese",
            "source_seg": "大众点评乌鲁木齐家居卖场频道为您提供高铁居然之家地址，电话，营业时间等最新商户信息，找装修公司，就上大众点评",
            "target_lang": "English",
            "target_seg": "Urumqi Home Furnishing Store Channel provides you with the latest business information such as the address, telephone number, business hours, etc., of high-speed rail, and find a decoration company, and go to the reviews.",
            "answer": """Critical:
accuracy/addition - "of high-speed rail"
Major:
accuracy/mistranslation - "go to the reviews"
Minor:
style/awkward - "etc.,"
""",
        },
}

FEW_SHOT_ORDER = ["ende", "encs", "zhen"]

# GEMBA uses English language names (few-shot keys use "English", "Chinese").
GEMBA_LANG_NAMES = {"enzh": ("English", "Chinese"), "zhen": ("Chinese", "English")}


def build_gemba_messages(source: str, translation: str, source_lang: str, target_lang: str) -> list:
    """= apply_template(TEMPLATE_GEMBA_MQM, data) in upstream (gemba_mqm_utils.py:6-15, 152-184, 232)."""
    msgs = [{"role": "system", "content": SYSTEM_MESSAGE}]
    for key in FEW_SHOT_ORDER:
        shot = FEW_SHOTS[key]
        msgs.append({"role": "user", "content": TEMPLATE.format(**shot)})
        msgs.append({"role": "assistant", "content": shot["answer"]})
    msgs.append({"role": "user", "content": TEMPLATE.format(
        source_lang=source_lang, source_seg=source, target_lang=target_lang, target_seg=translation)})
    return msgs


def parse_mqm_answer(x, list_mqm_errors=False):
    """Verbatim logic of upstream parse_mqm_answer for the plain-text branch
    (gemba_mqm_utils.py:95-149); the '{"improved translation"' JSON branch
    (lines 87-92) belongs to a different GEMBA variant and is not reachable
    with this prompt. print() side effects removed. Returns -score (0..-25)."""
    if x is None:
        return None
    x = str(x).lower()
    errors = {'critical': [], 'major': [], 'minor': []}
    error_level = None
    for line in x.split('\n'):
        line = line.strip()
        if "no-error" in line or "no error" in line or "" == line:
            continue
        if "critical:" == line:
            error_level = "critical"
            continue
        elif "major:" == line:
            error_level = "major"
            continue
        elif "minor:" == line:
            error_level = "minor"
            continue
        if error_level is None:
            continue
        if "non-translation" in line:
            errors["critical"].append(line)
        else:
            errors[error_level].append(line)

    error_classes = defaultdict(list)
    final_score = 0
    error_counter = 0
    for error_level in ['critical', 'major', 'minor']:
        if error_level not in errors:
            continue
        for error in errors[error_level]:
            if error_counter < 5 and not list_mqm_errors:
                final_score += 25 if error_level == 'critical' else 5 if error_level == 'major' else 1
                error_counter += 1
            error_classes[error_level].append(error)
    if final_score > 25:
        final_score = 25
    if list_mqm_errors:
        return error_classes
    return -final_score


def gemba_parse_ok(x) -> bool:
    """DECISIONS_LOG D-13: a response counts as parsed iff it contains at
    least one severity header line ('critical:'/'major:'/'minor:') or a
    'no-error' marker."""
    if not x:
        return False
    for line in str(x).lower().split("\n"):
        line = line.strip()
        if line in ("critical:", "major:", "minor:") or "no-error" in line or "no error" in line:
            return True
    return False


def gemba_to_1_5(gemba_score):
    """R3 plan 2.7: p = -GEMBA score; same formula as human_score."""
    if gemba_score is None:
        return None
    p = -float(gemba_score)
    return 1.0 + 4.0 * (1.0 - min(p, 10.0) / 10.0)
