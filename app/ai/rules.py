"""Deterministic triage using only the two supplied text fields."""

import re

from app.ai.cards import tokens
from app.ai.schemas import SUMMARY_LIMIT, Category, Priority, Suggestion

_HARM = (
    r"втрата даних|дані втрачено|втрачено дані|порушення контролю доступу|"
    r"порушено контроль доступу|порушено доступ|несанкціонований доступ|"
    r"отримав доступ до чуж\w*"
)
_HARM_SIGNAL = re.compile(rf"\b(?:{_HARM})\b")
_UNCONFIRMED_HARM = re.compile(
    rf"\b(?:не(?: було)?|можлив[аеий]) (?:{_HARM})\b|"
    rf"\b(?:{_HARM}|втрати даних) "
    r"(?:немає|не було|не підтверджен\w*|не зафіксован\w*|відсутн\w*)\b|"
    r"\b(?:ризик|без|немає) (?:втрат[аи] даних|порушення контролю доступу)\b"
)
_BACKEND_SIGNAL = re.compile(
    r"\b(?:api|sql|бд|сервер\w*|баз[аиіу] даних|збереж\w*|зберіга\w*)\b"
)
_BLOCKED_SIGNAL = re.compile(
    r"\b(?:зупини\w*|недоступн\w*|не працю\w*|неможливо|заблокован\w*)\b"
)


def _category(text: str, clauses: list[str]) -> Category:
    if re.search(
        r"\b(?:вхід|входу|ввійти|увійти|парол\w*|сесі\w*|обліков\w* запис\w*|"
        r"порушено доступ|немає доступу|відмовлено в доступі|"
        r"прав\w* доступу|контрол\w* доступу|несанкціонован\w* доступ\w*|"
        r"авторизац\w*|автентифікац\w*|доступ до чуж\w*)\b",
        text,
    ):
        return "account"
    if re.search(r"\b(?:документац\w*|інструкц\w*|побажан\w*|посібник\w*)\b", text):
        # A component and outage in the same clause outweigh a documentation reference.
        if any(
            _BACKEND_SIGNAL.search(clause) and _BLOCKED_SIGNAL.search(clause)
            for clause in clauses
        ):
            return "backend"
        return "other"
    if _BACKEND_SIGNAL.search(text):
        return "backend"
    if re.search(
        r"\b(?:інтерфейс\w*|верстк\w*|верстці|кнопк\w*|кнопці|форм[аиуі]|"
        r"іконк\w*|піксел\w*|візуальн\w*)\b",
        text,
    ):
        return "frontend"
    return "other"


def _priority(text: str, clauses: list[str]) -> Priority:
    # A negation in another sentence or input field cannot suppress confirmed harm.
    if any(
        _HARM_SIGNAL.search(_UNCONFIRMED_HARM.sub(" ", clause)) for clause in clauses
    ):
        return "high"
    blocked = _BLOCKED_SIGNAL.search(text)
    everyone = re.search(r"\b(?:для всіх|для усіх|усім|всім)\b", text)
    no_alternative = re.search(
        r"\b(?:без (?:альтернатив\w*|обходу|обхідного шляху)|"
        r"(?:обхідного шляху|альтернативи) немає|немає (?:обхідного шляху|альтернативи))\b",
        text,
    )
    core = re.search(
        r"\b(?:основн\w* функці\w*|ключов\w* функці\w*|збереження|вхід|сервіс|система|продукт)\b",
        text,
    )
    partial = re.search(
        r"\b(?:не для [ву]сіх|не всім|не усім|частков\w*|частин\w* користувач\w*|"
        r"є обхідний шлях|обхідний шлях (?:є|існує))\b",
        text,
    )
    if core and blocked and everyone and no_alternative and not partial:
        return "high"
    if blocked or partial or re.search(r"\b(?:обхідний шлях|не може)\b", text):
        return "medium"
    if re.search(r"\b(?:косметичн\w*|описка|друкарськ\w*|піксел\w*|одруківка)\b", text):
        return "low"
    if re.search(r"\b(?:додати|просимо|побажан\w*|візуальн\w*)\b", text) and re.search(
        r"\b(?:збоїв немає|без збоїв|(?:все|усе|функції|дії) працю\w*)\b", text
    ):
        return "low"
    return "medium"


class RuleBasedClassifier:
    def classify(self, title: str, description: str) -> Suggestion:
        clauses = [
            " ".join(words)
            for field in (title, description)
            for clause in re.split(r"[.!?…;。！？；\r\n]+", field)
            if (words := tokens(clause))
        ]
        text = " ".join(clauses)
        summary = " ".join((description.strip() or title).split())
        if not text:
            summary = "Бракує опису проблеми та її наслідків."
        elif len(summary) > SUMMARY_LIMIT:
            summary = summary[: SUMMARY_LIMIT - 1].rstrip() + "…"
        return Suggestion(
            category=_category(text, clauses),
            priority=_priority(text, clauses),
            summary=summary,
        )
