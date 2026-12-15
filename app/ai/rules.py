"""Deterministic triage using only the two supplied text fields."""

import re

from app.ai.cards import tokens
from app.ai.schemas import SUMMARY_LIMIT, Category, Priority, Suggestion


def _category(text: str) -> Category:
    if re.search(
        r"\b(?:вхід|входу|ввійти|увійти|парол\w*|сесі\w*|обліков\w* запис\w*|"
        r"порушено доступ|немає доступу|відмовлено в доступі|"
        r"прав\w* доступу|контрол\w* доступу|несанкціонован\w* доступ\w*|"
        r"авторизац\w*|автентифікац\w*|доступ до чуж\w*)\b",
        text,
    ):
        return "account"
    if re.search(r"\b(?:документац\w*|інструкц\w*|побажан\w*)\b", text):
        return "other"
    if re.search(
        r"\b(?:api|sql|бд|сервер\w*|баз[аиіу] даних|збереж\w*|зберіга\w*)\b", text
    ):
        return "backend"
    if re.search(
        r"\b(?:інтерфейс\w*|верстк\w*|верстці|кнопк\w*|кнопці|форм[аиуі]|"
        r"іконк\w*|піксел\w*|візуальн\w*)\b",
        text,
    ):
        return "frontend"
    return "other"


def _priority(text: str) -> Priority:
    # Ignore explicitly negated or hypothetical harm before checking severity.
    harm = re.sub(
        r"\b(?:не втрачено дані|не порушено контроль доступу|дані втрачено не було)\b|"
        r"\b(?:втрати даних|втрата даних|порушення контролю доступу) (?:немає|не було|не підтверджен\w*)\b|"
        r"\b(?:ризик|без|можлива|можливе|немає) (?:втрат[аи] даних|порушення контролю доступу)\b",
        "",
        text,
    )
    if re.search(
        r"\b(?:втрата даних|дані втрачено|втрачено дані|порушення контролю доступу|"
        r"порушено контроль доступу|порушено доступ|несанкціонований доступ|отримав доступ до чуж\w*)\b",
        harm,
    ):
        return "high"
    blocked = re.search(
        r"\b(?:зупини\w*|недоступн\w*|не працю\w*|неможливо|заблокован\w*)\b", text
    )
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
        r"\b(?:не для [ву]сіх|не всім|не усім|частков\w*|частин\w* користувач\w*|є обхідний шлях)\b",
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
        text = " ".join(tokens(f"{title} {description}"))
        summary = " ".join((description.strip() or title).split())
        if not text:
            summary = "Бракує опису проблеми та її наслідків."
        elif len(summary) > SUMMARY_LIMIT:
            summary = summary[: SUMMARY_LIMIT - 1].rstrip() + "…"
        return Suggestion(
            category=_category(text), priority=_priority(text), summary=summary
        )
