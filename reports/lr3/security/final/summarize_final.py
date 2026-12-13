"""Build final tables from completed local logs and immutable author evidence."""

import csv
import json
import re
from pathlib import Path

from security_runner import FIX, M3, OUT, R0, T1


def load(name):
    return json.loads((OUT / name).read_text())


def meta(label):
    return load(label + '.metadata.json')


def canonical(issue):
    return dict(rule=issue['test_id'], name=issue['test_name'],
                location=issue['filename'].replace('\\', '/').removeprefix('./'),
                line=issue['line_number'], severity=issue['issue_severity'],
                confidence=issue['issue_confidence'], claim=issue['issue_text'],
                cwe=issue.get('issue_cwe', {}).get('id'))


def table(rows, fields):
    return '\n'.join(['| ' + ' | '.join(fields) + ' |',
                      '| ' + ' | '.join(['---'] * len(fields)) + ' |'] +
                     ['| ' + ' | '.join(str(row[k]) for k in fields) + ' |' for row in rows])


def main():
    env = load('environment.json')
    audit = load('marko-evidence-audit.json')
    summary, registry, issues = [], [], {}
    for label, sha in [('r0', R0), ('m3', M3), ('m3-fixed', FIX)]:
        report = load('bandit-' + label + '.json')
        assert report['errors'] == []
        run = meta('bandit-' + label)
        assert run['exit_code'] in (0, 1)
        normalized = [canonical(x) for x in report['results']]
        issues[label] = normalized
        totals = report['metrics']['_totals']
        summary.append(dict(case=label, source_sha=sha, findings=len(normalized), errors=0,
                            severity_h_m_l='/'.join(str(totals['SEVERITY.' + level]) for level in ['HIGH','MEDIUM','LOW']),
                            confidence_h_m_l='/'.join(str(totals['CONFIDENCE.' + level]) for level in ['HIGH','MEDIUM','LOW']),
                            loc=totals['loc'], exit_code=run['exit_code'], seconds=round(run['seconds'], 3)))
        by_key = {(x['rule'], x['location'], x['line']): x for x in normalized}
        keys = [('B608','app/data/applications.py',54), ('B608','app/data/applications.py',65),
                ('B101','app/services/auth.py',151)]
        assert set(by_key) == set(keys), 'Unexpected scanner observations: review required'
        for i, key in enumerate(keys, 1):
            finding = by_key[key]
            registry.append(dict(id=f'BND-0{i}', source='Bandit 1.9.4 (local comparative scan)',
                                 case=label, code_sha=sha, rule=finding['rule'],
                                 location=finding['location']+':'+str(finding['line']),
                                 severity=finding['severity'], confidence=finding['confidence'],
                                 claim=finding['claim'], scanner_observation='CONFIRMED',
                                 status='REFUTED' if i < 3 else 'NOT VERIFIED',
                                 verification_method=('Constant column-list provenance and bound input checks from R0 review; exact finding-source blobs identical across all three versions; fresh scan comparison' if i < 3 else 'Assertion is removed under optimization; API validates company_name and DB rejects NULL; no supported-runtime bypass demonstrated'),
                                 evidence=f'final/bandit-{label}.json; final/bandit-{label}.metadata.json; final/source-verification.json; r0-review.md; analysis.stdout.log',
                                 decision=('No SQL-injection path demonstrated in these exact functions; do not suppress or change code' if i < 3 else 'Keep actual-defect claim NOT VERIFIED; no automatic fix or suppression'),
                                 human_acceptance='PENDING: Hlib and coordinator review'))
    key = lambda x: json.dumps(x, sort_keys=True)
    baseline = {key(x) for x in issues['r0']}
    deltas = {label: dict(added=len({key(x) for x in observations}-baseline),
                          removed=len(baseline-{key(x) for x in observations}))
              for label, observations in issues.items()}
    comparison = dict(scan_scope='app/', bandit_version=env['packages']['bandit'],
                      reports=summary, normalized_findings=issues, delta_vs_r0=deltas,
                      interpretation='Zero finding delta does not imply absence of the qualified behavioral M3 defect.')
    (OUT / 'bandit-comparison.json').write_text(json.dumps(comparison, indent=2)+'\n')
    with (OUT / 'scan-summary.csv').open('w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=list(summary[0]), lineterminator='\n');writer.writeheader();writer.writerows(summary)
    with (OUT / 'findings-registry.csv').open('w', newline='') as f:
        writer=csv.DictWriter(f, fieldnames=list(registry[0]), lineterminator='\n');writer.writeheader();writer.writerows(registry)
    (OUT / 'findings-registry.json').write_text(json.dumps(registry, indent=2)+'\n')
    local=[]
    for label, expected in [('r0-t0',328),('r0-t1',354)]:
        nodes=load(label+'-nodes.json')
        assert sorted(nodes)==load('marko-'+('t0' if expected==328 else 't1')+'-nodes.json')
        text=(OUT/(label+'.stdout.log')).read_text()
        assert f'{expected} passed' in text and meta(label)['exit_code']==0
        last=[l for l in text.splitlines() if re.search(r'\bpassed\b',l)][-1]
        local.append(dict(run=label, result=last, exit=0))
    for label in ['control-r0','control-m3','control-m3-fixed','ruff-frozen-t1','ruff-m3-fixed-t1']:
        assert meta(label)['exit_code']==0
        text=(OUT/(label+'.stdout.log')).read_text()
        local.append(dict(run=label, result='QUALIFICATION PASS' if label.startswith('control') else text.strip(), exit=0))
    result=dict(local_verification=local, collection_equivalence='Exact node IDs match Marko: 328 T0 and 354 T1',
                author_review=audit['technical_recommendation'], human_acceptance='PENDING',
                comparative_scans=summary, deltas=deltas)
    (OUT/'results-summary.json').write_text(json.dumps(result,indent=2)+'\n')
    scan_table=table(summary,['case','findings','errors','severity_h_m_l','confidence_h_m_l','loc','exit_code'])
    verification_table=table(local,['run','result','exit'])
    report=f'''# LR3 — Final security evidence: Bandit and Ruff

Дата: 2026-12-13. Учасник: Тимбота Гліб. Матеріали підготовлено за допомогою Codex. Це фактичний технічний звіт; особисте приймання Глібом і людське рев'ю координатора не підміняються результатом агента.

## Підстава та точні версії

Координатор офіційно закрив G5/G6 і дозволив незалежні експерименти. [Frozen instruction](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/blob/{T1}/docs/lr3-mutation-execution.md). Evidence-гілка `lab03/security-final` створена від `lab03/final-report`, base `a5d58a99bafd7336a8b00a632c2d8c4803e8111a`.

- R0: `{R0}`, app tree `593c7eb31d8de32b0cc14677112a3d8814f166cb`.
- M3: `{M3}`, app tree `44c70a8b0516b115d99a0b55510018099e6aa002`.
- M3-fixed: `{FIX}`, app tree дорівнює R0.
- Frozen T1: `{T1}`, tests tree `468be5ca1035c9b2e80e5bcedcf259b35ffc42fd`.
- Annotated tag `lab03-t1-frozen`: object `1c9ad60d6c755d5dcdd09ec92b32d36b633f5b9a`, peeled commit дорівнює Frozen T1.
- Evidence Марка: `2440b5f8a9dee635b68aa8801ad1691effbc75c0`, [PR #11](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/11).

Parent M3 = R0; parent fixed = M3. Обидва patch змінюють тільки `app/data/internships.py`. Fixed app tree повністю дорівнює R0; T0/T1 не змінювалися. Подробиці: `source-verification.json`, `m3.patch`, `m3-fixed.patch`.

## Локальне середовище

Python {env['python'].split()[0]}, SQLite {env['sqlite']}, {env['platform']}, {env['machine']}. Всі 39 пакетів відповідають canonical lock SHA-256 `c5b31b1f597d3e294294a8c659fcffd523e06709b81a2ee8217b4e199ec0064d`; pip check PASS. Bandit {env['packages']['bandit']}, Ruff {env['packages']['ruff']}, pytest {env['packages']['pytest']}.

Використано нове ізольоване virtualenv зі stdlib Python 3.14.5: попереднє локальне середовище мало відсутню stdlib і не використовувалося. Bootstrap provenance UV wheel із PyPI з перевіреною SHA-256 — `bootstrap.json`. Відмінності від Windows-середовища Марка: OS/архітектура та SQLite; не порівнюємо час між хостами. Всі власні jobs виконано послідовно одним interpreter, з однаковими пакетами і командами для відповідних поверхонь.

`app` є namespace package; import origin перевірено через `app.main.__file__`, а не `app.__file__`. Runner перед кожним job звіряє `app/` і `tests/` з заявленими source SHA, відсутність untracked sources, фактичний import origin; в metadata записано обидва SHA/tree, command, interpreter, UTC start, duration та exit code. Synthetic DB використовує tmp_path/TemporaryDirectory; кваліфікаційний контроль виконує штатний startup з DELETE journal mode. Сканування не змінює SQLite або джерела застосунку.

## Незалежне локальне підтвердження

{verification_table}

Колекції T0/T1 локально дорівнюють не лише за кількістю, а й за кожним повним node ID колекціям Марка: 328/354. Прогони R0 baseline отримані локально; віддалені timing/pytest результати не видані за власні.

На трьох незалежних checkout повторено оригінальний control.py Марка без змін. Звичайна назва не змінюється. Для O'Brien Internship POST 201, owner GET 200 і SQLite повертають U+0027 на R0/fixed та U+2019 на M3; ID узгоджені, статус Draft. Оригінал скрипту та його source hash збережено. Це кваліфікація вже опублікованих Git objects; новий мутаційний код не створювався.

У локальному pytest збережені warnings: StarletteDeprecationWarning і PytestCacheWarning через недоступний для запису ignored cache в checkout. Вони не є test failures; колекції та assertions пройшли. Пакети/код не змінювались для усунення warnings. Докладні логи та metadata дозволяють відрізнити warnings від відмов.

## Порівняльний Bandit

Три нові фактичні scans: `python -B -m bandit -r app -f json -o <separate JSON>`, кожен з кореня відповідного exact-source checkout; без nosec, виключень правил чи зміни scope. Stdout, stderr і JSON збережено окремо.

{scan_table}

Поля severity/confidence наведені як HIGH/MEDIUM/LOW. Exit 1 тут означає findings; всі JSON валідні й мають errors=[]. Наявність findings не робить scan зірваним. По кожній версії 3 повідомлення стосуються тих самих трьох місць, а не дев'яти різних дефектів.

Нормалізоване порівняння rule ID, relative filename, line, severity, confidence, claim і CWE: delta відносно R0 — {json.dumps(deltas,ensure_ascii=False)}. `bandit-comparison.json` містить повні normalized observations. LOC M3 змінюється через три додані рядки; це не finding delta.

**Bandit не розрізнив R0 і кваліфікований M3 за повідомленнями.** Це допустимий нульовий результат: мутація змінює символ у назві, зберігаючи parameterized SQL. Відсутність нових findings не доводить відсутність поведінкового дефекту; його доводять qualification і цільовий test oracle.

## Оновлений findings registry

`findings-registry.csv/json` у цьому каталозі та оновлені кореневі registry містять 9 прив'язок: BND-01/02/03 для кожного точного SHA. Це три логічні знаходки на трьох версіях.

- BND-01/BND-02 (B608): факт SQL f-string CONFIRMED, твердження про SQL injection REFUTED у перевірених функціях. `_CANDIDATE_FIELDS` — literal; зовнішні значення передаються bind-параметрами. Source blobs `app/data/applications.py` і `app/services/auth.py` однакові на всіх трьох версіях, тому межі попереднього R0 аналізу збережені. Докази: попередній `../r0-review.md`, його parameter-binding controls, `source-verification.json` та три нові scans.
- BND-03 (B101): assert і його видалення під оптимізацією — підтверджений факт; **NOT VERIFIED як реальна вразливість**. Публічна API-валідація та DB NOT NULL лишаються; обхід або порушення persisted інваріанта не продемонстровано. Оптимізований HTTP signup тут не перевірявся.

Production code не виправлявся, suppressions не додавались. Загальна безпека і повна класифікація BND-03 не заявляються. Людське приймання висновків PENDING; precision не обчислюється за незавершеної класифікації.

## Фінальний Ruff

Два фактичні exit-0 прогони `python -B -m ruff check app tests --select E4,E7,E9,F,I`: Frozen T1 + R0 app; Frozen T1 + M3-fixed app. Обидва: All checks passed! Fixed app tree дорівнює R0, тому використано той самий незмінний Frozen T1 checkout із різними перевіреними app_source у paired metadata; restore байтово однакових source-файлів не потрібен.

## Review та межі завершення

За доказами Марка і власною перевіркою: **RECOMMEND ACCEPTED WITH DOCUMENTED LIMITATIONS** для M3. Повне обґрунтування — `m3-independent-review.md`; 99 hashes джерельного пакета перевірено. Первинні нецільові failures у Марка збережені, причини не встановлено; цільовий дефект і відновлення від них відокремлені. Два послідовні target/full fixed цикли 2/3 успішні за evidence SHA.

Власні повні mutation-T0/T1 та repeated full-fixed прогони не повторювались: ці клітинки атрибутовано Марку й перевірено за immutable evidence, а локально повторено R0 T0/T1 та qualification всіх трьох версій. Це незалежний технічний review, а не засвідчення особистого рішення людини чи закриття G9/G10.

Незмінні історичні R0-докази зберігаються у батьківському каталозі. Поточний пакет має власний SHA256SUMS; кореневий manifest оновлено рекурсивно без перезапису історичних raw logs. Мутаційні/fix гілки не зливалися; до документаційної гілки додаються тільки звіти, scripts, metadata та logs. Особисте підтвердження незалежного рецензента Гліба і приймання Давидом залишаються окремими людськими діями.
'''
    (OUT/'final-summary.md').write_text(report)
    author_table=table([dict(run=x['label'],exit=x['exit_code'],result='; '.join(x['summary'][-2:])) for x in audit['runs']],['run','exit','result'])
    review=f'''# Незалежне технічне рев'ю M3 — Тимбота Гліб

Дата: 2026-12-13. Технічний аналіз підготовлено Codex за дорученням Гліба. Особисте рішення Гліба PENDING; автоматичної approval або merge PR #11 не виконано.

Перевірений evidence SHA: `2440b5f8a9dee635b68aa8801ad1691effbc75c0`, [PR #11](https://github.com/NureVarchenkoMykola/AI-in-software-engineering/pull/11). R0 `{R0}`, M3 `{M3}`, fixed `{FIX}`, Frozen T1 `{T1}`. Трасування: FR-16/18, AC-07.1/07.10, TR-0044/0053, API-15/16.

## Перевірені інваріанти

- M3 має єдиного очікуваного parent R0, fixed має parent M3. Для обох ranges diff містить тільки app/data/internships.py.
- M3 змінює лише insert_draft: literal U+0027 замінюється U+2019 у title перед parameter binding. _parameters не змінено; SQL-параметризацію збережено.
- Fixed відновлює exact R0 app tree. Тестові дерева незмінні; Frozen T1 має очікувані 354 cases.
- Перевірено всі 99 entries оригінального manifest проти Git blobs, а не локальних переписаних логів. Повний audit з hashes і paired source metadata — marko-evidence-audit.json.
- Повні node ID набори: author R0/T0 = mutation/T0, author R0/T1 = mutation/T1. Локальні R0 collections також збігаються.
- Qualification verified R0/M3/fixed підтверджує звичайну й апострофну назви на POST, GET та SQLite. Оригінальні control-r0/control-mutation не зараховані: source-import check був некоректний; є verified replacements.

## Фактичні результати автора

{author_table}

Локальна M3 матриця Марка: T0 SURVIVED (328 passed); T1 KILLED (353 passed, 1 failed), цільовий oracle `tests/api/test_internships.py::test_draft_title_preserves_ascii_apostrophe_in_response_and_storage` окремо падає на round-trip назви. Цільовий baseline R0 проходить. Для fixed target/full цикли 2 і 3 обидва проходять; це два послідовні успішні повтори після збереженого первинного failure. Заявляється лише M3, не загальна командна mutation score.

## Обмеження, які не приховуються

Первинний R0/T1 дав 500 замість 201 у history submit-first, а full-fixed-1 — 500 замість 403 у Moderator RBAC. Ці failures поза цільовим apostrophe oracle, не використані як kill M3 й не названі виправленими. Повторні targeted controls пройшли; повний R0/T1 retry та fixed-2/3 пройшли. Першопричини нестабільності не встановлено.

Runner adaptations Марка обґрунтовані: canonical LF lock замість CRLF робочої копії; перевірка app.main.__file__ для namespace package; terminating Resolve-Path. Змін застосунку чи frozen tests для приховування failures не виявлено. Частина Windows pytest bytes потребує Windows-1252 fallback для англомовних summaries; raw bytes не змінені, hashes перевірені.

## Власне незалежне підтвердження

Повторено без змін опублікований control.py на трьох exact checkouts: всі exit 0. Повторено локальні повні R0/T0 та R0/T1 з matching node IDs; actual results — final-summary.md та local metadata. Порівняльний Bandit має нульову finding delta, Ruff для frozen T1 та fixed+T1 проходить. Результати Марка не видані за локальні прогони; повну mutation matrix і repeated full-fixed локально не повторено.

## Технічне рішення

**RECOMMEND ACCEPTED WITH DOCUMENTED LIMITATIONS**: дефект M3 кваліфікований, oracle виявляє потрібне спотворення, fix повертає exact R0 реалізацію, tests не змінено, два успішні target/full fixed цикли підтверджено. Початкові нецільові збої залишаються задокументованим обмеженням. Особисте людське приймання Глібом і остаточне рішення координатора не заявляються як виконані.
'''
    (OUT/'m3-independent-review.md').write_text(review)
    print(scan_table)
    print(verification_table)
    print('Registry: 9 versioned records; technical M3 recommendation prepared; human acceptance PENDING.')


if __name__ == '__main__':
    main()
