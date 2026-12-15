# Student Internship Manager — REST API Contract

**Шлях:** `docs/api-contract.md`  
**Редакція:** 0.2 — етап 8 ЛР1, уточнення трасування та застосовності помилок.  
**Нормативна база:** `requirements.md` v0.6 (SRS v1.1 + LR1-D/CH), `architecture.md` v0.3.  
**Статус:** API CONTRACT DESIGN v0.2 — HUMAN REVIEW NOT VERIFIED. Не реалізація, не OpenAPI YAML. Усі execution tests NOT RUN.

> **Актуалізація LR2-INT-02 (30.11.2026): HUMAN REVIEW NOT VERIFIED.** Команда не може незалежно підтвердити задеклароване перехресне людське рев’ю ЛР1, його дати, авторство та PASS. Це не є твердженням, що рев’ю не відбулося. GitHub `main` і `lab01-spec` перевірено: обидва вказують на `99b923126dee22e7f3d86cc503da8d196c60b059`. Історичні записи ЛР1 та `lb1/` збережено; поточні статуси визначаються LR2-INT-02. Погодження викладачем масштабу і зрізів ЛР2 — OPEN. Усі програмні перевірки — NOT RUN. Див. [baseline reconciliation](baseline-reconciliation.md) та [план ЛР2](lr2-implementation-plan.md).

## 1. Межі та правила використання

- Базовий шлях `/api/v1` для продуктового та auth API; `GET /health` поза ним — технічна операція. Один REST контракт, Swagger UI — майбутня демонстрація. URL у прикладах відносні до `https://sim.example.org` (синтетичний host); localhost HTTP лише умовний виняток з синтетичними даними. HTTPS у deployment обов’язковий.
- Позначення ролей: S = Student, C = Company Representative, M = Moderator; Public — без обов’язкової сесії. System Administrator лише CLI, не продуктова роль. CLI bootstrap/staff provisioning та backup/restore не є endpoints. Немає Delete, refresh, password reset, зміни ролей, повного профілю кандидата, Notification Center, універсального PATCH Application.
- `Authorization: Bearer <...>` тільки для protected операцій; opaque token (не JWT), server-side digest, 24h fixed, revoked_at, роль із DB. Для JSON body — `Content-Type: application/json`, UTF-8; `Accept: application/json` (необов’язковий). `Cache-Control: no-store` на всіх відповідях з приватними даними, auth, mutable status та помилках; не кешувати сесії. 401 auth challenge `WWW-Authenticate: Bearer` для protected. Токени в пам’яті клієнта, не URL, не logs, не Git. Не передавати cookies як альтернативу. Auth response містить лише token/expires_at/role. 204 без body/content-type.
- Операції без body: відсутнє тіло, невідсутнє непорожнє тіло → 422 після scoped перевірок (окрім transport errors). GET не має бізнес-мутацій, зокрема expiry cleanup не є side effect GET. UI Open Apply, Cancel, Reset, вкладки, підтвердження Withdraw/Reject, навігація, візуальний Empty State — UI-only, крім явної команди. Немає endpoint для кожної кнопки.
- Усі path/query без оголошених параметрів не приймають query keys; unknown/repeated keys → 422. Path ID — канонічні додатні десяткові цифри, int64 max, без знаку/дробу, Reference — APP- з padding мінімум 6 цифр, canonical `printf('APP-%06d',id)`; нестандартна форма → 422, валідний відсутній →404. Path значення не є правом на ресурс. Відсутність own Profile/Company при дійсному акаунті відповідної ролі — внутрішнє порушення інваріанта, 500, не чужий ресурс.
- Створення та зміна статусу виконуються окремими командами, не статус через PATCH. HTTP-коди/бізнес-правила — requirements §6.2–6.9, §6.11. SQL, транзакції та компоненти — architecture §5–7; тут зовнішня форма, не новий state machine. Дата UTC ISO 8601 з Z, server time; UI Europe/Kyiv. Deadline YYYY-MM-DD inclusive local day; момент наступної доби виключний. Відсутність профілю не блокує Apply; Places інформаційне.
- Списки повертаються повністю для узгодженого навчального масштабу, без введення пагінації як нової бізнес-вимоги. Проєктний детермінізм: catalogue/management/review/application/candidates за внутрішнім id ASC (кандидатські ID не повертаються); dashboard той самий порядок; history changed_at,id ASC; latest unread created_at,id DESC. Нуль результатів 200, не 404. NFR-01 перевірити з повними даними; якщо потрібна пагінація — контрольоване уточнення.
- SR-05: повторне читання після успішної зміни, відкриття екрана, 409 stale, явного refresh; не WebSocket/SSE і не доказ real-time UI. Строгіша інтерпретація SR-05 — UI open. API в момент читання повертає узгоджений persisted snapshot; між запитами дані можуть змінитися. Після mutation відповідь — стан виконаної операції, не гарантія, що не було іншого commit.
- Схеми — JSON Schema 2020-12 reusable definitions у §3, не OpenAPI. `required` = обов’язкові ключі; відсутність у required = optional; `anyOf null` = nullable; default застосовується лише для Create/query, PATCH omission ніколи не перетворюється на default. Всі об’єкти strict allowlist (`additionalProperties:false`). Приклади — незалежні синтетичні snapshots узгодженого набору ID (компанія 3, практика 7, заявка 21, notification 4), не послідовний журнал HTTP-виконання. Значення токенів є placeholders. Деякі приклади показують різні допустимі стани того самого ресурсу.
- Кількість маршрутів відрізняється від прикладу Mini Issue Tracker через 10 US, три продуктові ролі, розділені приватні проєкції, дві state machines, auth, notification та AI. Погодження викладачем адаптованого обсягу не підтверджене (D-02/OQ-20).

## 2. Каталог операцій

| ID | Method | Path | operationId | Роль | Успіх | Фаза |
|---|---|---|---|---|---|---|
| API-01 | GET | `/health` | `health` | Public | 200 | ЛР2/3 |
| API-02 | POST | `/api/v1/auth/signup` | `signup` | Public | 201 | ЛР2/3 |
| API-03 | POST | `/api/v1/auth/login` | `login` | Public | 200 | ЛР2/3 |
| API-04 | POST | `/api/v1/auth/logout` | `logout` | S,C,M | 204 | ЛР2/3 |
| API-05 | GET | `/api/v1/students/me/profile` | `getOwnProfile` | S | 200 | ЛР2/3 |
| API-06 | PATCH | `/api/v1/students/me/profile` | `patchOwnProfile` | S | 200 | ЛР2/3 |
| API-07 | GET | `/api/v1/internships` | `listCatalogue` | S,C,M | 200 | ЛР2/3 |
| API-08 | GET | `/api/v1/internships/{internship_id}` | `getInternshipDetails` | S,C,M | 200 | ЛР2/3 |
| API-09 | POST | `/api/v1/internships/{internship_id}/applications` | `createApplication` | S | 201 | ЛР2/3 |
| API-10 | GET | `/api/v1/students/me/applications` | `listOwnApplications` | S | 200 | ЛР2/3 |
| API-11 | GET | `/api/v1/students/me/applications/{reference}` | `getOwnApplication` | S | 200 | ЛР2/3 |
| API-12 | POST | `/api/v1/students/me/applications/{reference}/save-draft` | `saveExistingDraft` | S | 200 | ЛР2/3 |
| API-13 | POST | `/api/v1/students/me/applications/{reference}/status-commands` | `commandOwnApplication` | S | 200 | ЛР2/3 |
| API-14 | GET | `/api/v1/companies/me/internships` | `listCompanyInternships` | C | 200 | ЛР2/3 |
| API-15 | POST | `/api/v1/companies/me/internships` | `createInternship` | C | 201 | ЛР2/3 |
| API-16 | GET | `/api/v1/companies/me/internships/{internship_id}` | `getCompanyInternship` | C | 200 | ЛР2/3 |
| API-17 | PATCH | `/api/v1/companies/me/internships/{internship_id}` | `patchCompanyInternship` | C | 200 | ЛР2/3 |
| API-18 | POST | `/api/v1/companies/me/internships/{internship_id}/commands` | `commandCompanyInternship` | C | 200 | ЛР2/3 |
| API-19 | GET | `/api/v1/moderation/internships` | `listModerationQueue` | M | 200 | ЛР2/3 |
| API-20 | GET | `/api/v1/moderation/internships/{internship_id}` | `getModerationInternship` | M | 200 | ЛР2/3 |
| API-21 | POST | `/api/v1/moderation/internships/{internship_id}/commands` | `moderateInternship` | M | 200 | ЛР2/3 |
| API-22 | GET | `/api/v1/companies/me/internships/{internship_id}/candidates` | `listCandidates` | C | 200 | ЛР2/3 |
| API-23 | POST | `/api/v1/companies/me/internships/{internship_id}/candidates/{reference}/status-commands` | `commandCandidate` | C | 200 | ЛР2/3 |
| API-24 | GET | `/api/v1/students/me/dashboard` | `getDashboard` | S | 200 | ЛР2/3 |
| API-25 | POST | `/api/v1/students/me/notifications/{notification_id}/mark-read` | `markNotificationRead` | S | 200 | ЛР2/3 |
| API-26 | POST | `/api/v1/students/me/ai/recommendations` | `recommendInternships` | S | 200 | ЛР4 |
| API-27 | POST | `/api/v1/companies/me/internships/{internship_id}/triage` | `triageInternship` | C | 200 | ЛР4, base/agent |

Каталог із доповненням ЛР4 містить 27 операцій method/path (24 core, 1 health і 2 AI), 24 шаблони шляхів. CLI окремо. Історичні підрахунки ЛР1 не включають API-27.

## 3. Reusable request/response schemas

Нижче один JSON-документ із `$defs`; посилання всередині — локальні. Для валідації прикладу береться відповідний `$ref`. Raw input string schemas умисно допускають whitespace/blank для подальшої нормалізації; structural schema не замінює доменну валідацію. Не підміняти validation JSON Schema перевіркою FastAPI, яка ще не існує.

### 3.1. Семантичні обмеження поверх structural schemas

| Поля | Нормативна нормалізація і перевірка |
|---|---|
| email/login | trim + lower (ідентичність єдина при Signup/Login), 1..254 code points, email-validator без DNS; перевірити синтаксис; зберігати погоджений ключ, не альтернативний канонічний email бібліотеки. Підтримку міжнародних адрес/спецдоменів уточнити при реалізації, не заявляти перевірку існування. Login невалідна форма 422, синтаксично валідні невірні credentials 401. |
| password | Signup 15..128 Unicode code points без trim/coercion; Login перевіряє ненормалізоване введення (1..128, порожнє/завелике 422); Argon2id, не логувати. |
| company_name/full_name/academic_group | trim, required nonblank; 1..200/150/50 відповідно; initial profile response full_name/group можуть null, при PATCH результуючі значення обов’язкові. |
| contact_email / phone_number | optional nullable, blank→null, email до 254 trim без підміни login; phone до 32 після trim, лише ASCII digits, початковий +, пробіли, дефіси, дужки; 7..15 цифр після розділювачів. |
| skills/interests/technology_stack | array до 50 *вхідних* елементів, trim 1..100 на елемент; reject blank/non-string/null; casefold dedup з першою появою та порядком; [] valid clear; Stack nonempty при Send. |
| title/direction/description/responsibilities/requirements/location/duration/mentor_contact | nullable Draft/Rejected, trim blank→null; max 150/150/5000/5000/5000/200/100/200; nonblank required Send; multiline requirements; Remote location real geography. |
| places/deadline/work_format | nullable Draft/Rejected, strict integer 1..int64 max (JSON integer literal, не 2.0, true або "2"), calendar date exact YYYY-MM-DD (не datetime), enum Remote/Office; blank invalid. Усі 12 полів Send required. |
| comment | optional null, trim blank→null, ≤500 code points; лише Reject. Approve з ключем comment навіть null →422. |
| text | AI free text trim 1..2000, no blank; sanitize recognizable contacts in text/skills/interests, outbound allowlist; зовнішні відповіді strict, score finite 0..1, не вигадувати записи. |
| timestamps/ID/ref | server-generated, canonical UTC; ID int64; reference canonical від ID, довжина 10..23; read links серверні relative paths тільки до дозволених API. |

`CatalogueQuery`: q optional string, trim, blank/no q не фільтрує; company_id optional positive int; direction/technology optional string trim/casefold exact match (порожній присутній filter →422, Reset видаляє ключ); work_format optional exact Remote/Office. q substring casefold у title/description/requirements, усі активні AND. Для C/M присутність будь-якого відомого student-only key (навіть blank/invalid) →403. Відсутність matching company_id не 404, [] (фільтр не resource lookup). Проєктний ліміт query text: до 2000 code points q, direction до150, technology до100; URL/request-target транспортні обмеження окремі. `MyApplicationsQuery` optional internship_id фільтрує лише own rows. `ApplicationDetailQuery` view=details default або resume; non-Draft resume 409. Невідомі query keys не ігнорувати.

Вихідні проєкції: `InternshipDetails` Student має обидва `can_apply` і `apply_block_reason` (null якщо true); C/M обидва відсутні. Для Student Closed/expired/Accepted/active пріоритет D-57. `StudentApplicationDetails` can_submit true лише Draft, Published, deadline valid, no other blocking pair; для non-Draft false/NOT_DRAFT. `CompanyInternshipRepresentation.last_rejection_comment` присутній тільки Rejected, може null; `allowed_actions` обчислюються з persisted state і guard, Applications доступна own. `ModeratorReviewRepresentation` тільки Pending Review; review_revision ≥1. `CandidateRepresentation` рівно 7 ключів; дві колекції, status відповідної групи. Не повертати внутрішні ID, login email, group або history кандидатам навіть після mutation. `NotificationReadResult` не розкриває Application іншого Student, тільки own notification_id/read_at; `DashboardRepresentation` короткий підсумок з own links via reference, latest_unread null коли count=0. `AIRecommendationResponse`: рекомендовані поля та реальні доступні Internship IDs/links, empty arrays для пустого результату, disclaimer завжди; UI fallback catalogue_url, при 503 клієнт має заздалегідь відомий шлях API-07, не потребує даних провайдера. Score JSON number, UI показує до двох десяткових знаків. Не вводити додаткові DB fields під ці response keys.

### 3.2. JSON Schema definitions (структурний контракт)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$defs": {
    "StudentSignupRequest": {
      "type": "object",
      "properties": {
        "email": {
          "type": "string",
          "minLength": 0
        },
        "password": {
          "type": "string",
          "minLength": 15,
          "maxLength": 128
        },
        "role": {
          "type": "string",
          "enum": [
            "Student"
          ]
        }
      },
      "required": [
        "email",
        "password",
        "role"
      ],
      "additionalProperties": false
    },
    "CompanySignupRequest": {
      "type": "object",
      "properties": {
        "email": {
          "type": "string",
          "minLength": 0
        },
        "password": {
          "type": "string",
          "minLength": 15,
          "maxLength": 128
        },
        "role": {
          "type": "string",
          "enum": [
            "Company Representative"
          ]
        },
        "company_name": {
          "type": "string",
          "minLength": 0
        }
      },
      "required": [
        "email",
        "password",
        "role",
        "company_name"
      ],
      "additionalProperties": false
    },
    "SignupRequest": {
      "oneOf": [
        {
          "$ref": "#/$defs/StudentSignupRequest"
        },
        {
          "$ref": "#/$defs/CompanySignupRequest"
        }
      ]
    },
    "LoginRequest": {
      "type": "object",
      "properties": {
        "email": {
          "type": "string",
          "minLength": 0
        },
        "password": {
          "type": "string",
          "minLength": 1,
          "maxLength": 128
        }
      },
      "required": [
        "email",
        "password"
      ],
      "additionalProperties": false
    },
    "AuthResponse": {
      "type": "object",
      "properties": {
        "token": {
          "type": "string",
          "minLength": 1
        },
        "expires_at": {
          "type": "string",
          "minLength": 1,
          "format": "date-time",
          "pattern": "Z$"
        },
        "role": {
          "type": "string",
          "enum": [
            "Student",
            "Company Representative",
            "Moderator"
          ]
        }
      },
      "required": [
        "token",
        "expires_at",
        "role"
      ],
      "additionalProperties": false
    },
    "StudentProfileResponse": {
      "type": "object",
      "properties": {
        "full_name": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "academic_group": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 50
            },
            {
              "type": "null"
            }
          ]
        },
        "contact_email": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 254,
              "format": "email"
            },
            {
              "type": "null"
            }
          ]
        },
        "phone_number": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 32
            },
            {
              "type": "null"
            }
          ]
        },
        "skills": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "interests": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        }
      },
      "required": [
        "full_name",
        "academic_group",
        "contact_email",
        "phone_number",
        "skills",
        "interests"
      ],
      "additionalProperties": false
    },
    "StudentProfilePatch": {
      "type": "object",
      "properties": {
        "full_name": {
          "type": "string",
          "minLength": 0
        },
        "academic_group": {
          "type": "string",
          "minLength": 0
        },
        "contact_email": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "phone_number": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "skills": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 0
          },
          "maxItems": 50
        },
        "interests": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 0
          },
          "maxItems": 50
        }
      },
      "required": [],
      "additionalProperties": false,
      "minProperties": 1
    },
    "InternshipCreate": {
      "type": "object",
      "properties": {
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "direction": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 0
          },
          "maxItems": 50,
          "default": []
        },
        "description": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "responsibilities": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "requirements": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "places": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 1,
              "maximum": 9223372036854775807
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "duration": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "mentor_contact": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ],
          "default": null
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "InternshipPatch": {
      "type": "object",
      "properties": {
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "direction": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 0
          },
          "maxItems": 50
        },
        "description": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "responsibilities": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "requirements": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "places": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 1,
              "maximum": 9223372036854775807
            },
            {
              "type": "null"
            }
          ]
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "duration": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "mentor_contact": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [],
      "additionalProperties": false,
      "minProperties": 1
    },
    "InternshipCard": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "status": {
          "type": "string",
          "enum": [
            "Published"
          ]
        },
        "company_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline_expired": {
          "type": "boolean"
        }
      },
      "required": [
        "internship_id",
        "title",
        "status",
        "company_id",
        "company_name",
        "technology_stack",
        "location",
        "work_format",
        "deadline",
        "deadline_expired"
      ],
      "additionalProperties": false
    },
    "CatalogueResponse": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/InternshipCard"
      }
    },
    "InternshipDetails": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "status": {
          "type": "string",
          "enum": [
            "Published",
            "Closed"
          ]
        },
        "company_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline_expired": {
          "type": "boolean"
        },
        "direction": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "description": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "responsibilities": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "requirements": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "places": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 1,
              "maximum": 9223372036854775807
            },
            {
              "type": "null"
            }
          ]
        },
        "duration": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 100
            },
            {
              "type": "null"
            }
          ]
        },
        "mentor_contact": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "can_apply": {
          "type": "boolean"
        },
        "apply_block_reason": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "CLOSED",
                "DEADLINE_EXPIRED",
                "ALREADY_ACCEPTED",
                "ACTIVE_APPLICATION"
              ]
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "internship_id",
        "title",
        "status",
        "company_id",
        "company_name",
        "technology_stack",
        "location",
        "work_format",
        "deadline",
        "deadline_expired",
        "direction",
        "description",
        "responsibilities",
        "requirements",
        "places",
        "duration",
        "mentor_contact"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "required": [
              "can_apply"
            ]
          },
          "then": {
            "required": [
              "apply_block_reason"
            ]
          }
        },
        {
          "if": {
            "required": [
              "apply_block_reason"
            ]
          },
          "then": {
            "required": [
              "can_apply"
            ]
          }
        }
      ]
    },
    "CompanyInternshipRepresentation": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "company_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "status": {
          "type": "string",
          "enum": [
            "Draft",
            "Pending Review",
            "Published",
            "Rejected",
            "Closed"
          ]
        },
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "direction": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "description": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "responsibilities": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "requirements": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "places": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 1,
              "maximum": 9223372036854775807
            },
            {
              "type": "null"
            }
          ]
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "duration": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 100
            },
            {
              "type": "null"
            }
          ]
        },
        "mentor_contact": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ]
        },
        "last_rejection_comment": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 500
            },
            {
              "type": "null"
            }
          ]
        },
        "allowed_actions": {
          "type": "array",
          "items": {
            "type": "string",
            "enum": [
              "edit",
              "send_for_review",
              "close",
              "applications"
            ]
          },
          "uniqueItems": true
        }
      },
      "required": [
        "internship_id",
        "company_id",
        "company_name",
        "status",
        "title",
        "direction",
        "technology_stack",
        "description",
        "responsibilities",
        "requirements",
        "places",
        "location",
        "work_format",
        "duration",
        "mentor_contact",
        "deadline",
        "allowed_actions"
      ],
      "additionalProperties": false,
      "allOf": [
        {
          "if": {
            "properties": {
              "status": {
                "const": "Rejected"
              }
            }
          },
          "then": {
            "required": [
              "last_rejection_comment"
            ]
          },
          "else": {
            "not": {
              "required": [
                "last_rejection_comment"
              ]
            }
          }
        }
      ]
    },
    "CompanyInternshipList": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/CompanyInternshipRepresentation"
      }
    },
    "ModeratorReviewRepresentation": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "status": {
          "type": "string",
          "enum": [
            "Pending Review"
          ]
        },
        "review_revision": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "title": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "direction": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "technology_stack": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "description": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "responsibilities": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "requirements": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 5000
            },
            {
              "type": "null"
            }
          ]
        },
        "places": {
          "anyOf": [
            {
              "type": "integer",
              "minimum": 1,
              "maximum": 9223372036854775807
            },
            {
              "type": "null"
            }
          ]
        },
        "location": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "work_format": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "Remote",
                "Office"
              ]
            },
            {
              "type": "null"
            }
          ]
        },
        "duration": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 100
            },
            {
              "type": "null"
            }
          ]
        },
        "mentor_contact": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 200
            },
            {
              "type": "null"
            }
          ]
        },
        "deadline": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 10,
              "maxLength": 10,
              "format": "date",
              "pattern": "^\\d{4}-\\d{2}-\\d{2}$"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "internship_id",
        "company_name",
        "status",
        "review_revision",
        "title",
        "direction",
        "technology_stack",
        "description",
        "responsibilities",
        "requirements",
        "places",
        "location",
        "work_format",
        "duration",
        "mentor_contact",
        "deadline"
      ],
      "additionalProperties": false
    },
    "ModeratorQueue": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/ModeratorReviewRepresentation"
      }
    },
    "ApplicationCreate": {
      "type": "object",
      "properties": {
        "initial_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted"
          ]
        }
      },
      "required": [
        "initial_status"
      ],
      "additionalProperties": false
    },
    "StudentApplicationStatusCommand": {
      "type": "object",
      "properties": {
        "expected_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "target_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        }
      },
      "required": [
        "expected_status",
        "target_status"
      ],
      "additionalProperties": false
    },
    "CompanyApplicationStatusCommand": {
      "type": "object",
      "properties": {
        "expected_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "target_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        }
      },
      "required": [
        "expected_status",
        "target_status"
      ],
      "additionalProperties": false
    },
    "ApplicationStatusCommand": {
      "type": "object",
      "properties": {
        "expected_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "target_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        }
      },
      "required": [
        "expected_status",
        "target_status"
      ],
      "additionalProperties": false
    },
    "StudentApplicationRepresentation": {
      "type": "object",
      "properties": {
        "application_reference": {
          "type": "string",
          "minLength": 10,
          "maxLength": 23,
          "pattern": "^APP-[0-9]{6,19}$"
        },
        "application_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "internship_title": {
          "type": "string",
          "minLength": 1,
          "maxLength": 150
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "submitted_at": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "format": "date-time",
              "pattern": "Z$"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "application_reference",
        "application_status",
        "internship_id",
        "internship_title",
        "company_name",
        "submitted_at"
      ],
      "additionalProperties": false
    },
    "StudentApplicationList": {
      "type": "array",
      "items": {
        "$ref": "#/$defs/StudentApplicationRepresentation"
      }
    },
    "HistoryEvent": {
      "type": "object",
      "properties": {
        "new_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "changed_at": {
          "type": "string",
          "minLength": 1,
          "format": "date-time",
          "pattern": "Z$"
        },
        "initiator_role": {
          "type": "string",
          "enum": [
            "Student",
            "Company Representative"
          ]
        }
      },
      "required": [
        "new_status",
        "changed_at",
        "initiator_role"
      ],
      "additionalProperties": false
    },
    "StudentApplicationDetails": {
      "type": "object",
      "properties": {
        "application_reference": {
          "type": "string",
          "minLength": 10,
          "maxLength": 23,
          "pattern": "^APP-[0-9]{6,19}$"
        },
        "application_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "internship_title": {
          "type": "string",
          "minLength": 1,
          "maxLength": 150
        },
        "company_name": {
          "type": "string",
          "minLength": 1,
          "maxLength": 200
        },
        "submitted_at": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "format": "date-time",
              "pattern": "Z$"
            },
            {
              "type": "null"
            }
          ]
        },
        "history": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/HistoryEvent"
          }
        },
        "can_submit": {
          "type": "boolean"
        },
        "submit_block_reason": {
          "anyOf": [
            {
              "type": "string",
              "enum": [
                "CLOSED",
                "DEADLINE_EXPIRED",
                "NOT_DRAFT",
                "ACTIVE_APPLICATION",
                "ALREADY_ACCEPTED"
              ]
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "application_reference",
        "application_status",
        "internship_id",
        "internship_title",
        "company_name",
        "submitted_at",
        "history",
        "can_submit",
        "submit_block_reason"
      ],
      "additionalProperties": false
    },
    "CandidateRepresentation": {
      "type": "object",
      "properties": {
        "full_name": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 150
            },
            {
              "type": "null"
            }
          ]
        },
        "application_reference": {
          "type": "string",
          "minLength": 10,
          "maxLength": 23,
          "pattern": "^APP-[0-9]{6,19}$"
        },
        "application_status": {
          "type": "string",
          "enum": [
            "Submitted",
            "Under Review",
            "Interview",
            "Accepted",
            "Rejected",
            "Withdrawn"
          ]
        },
        "skills": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "interests": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1,
            "maxLength": 100
          },
          "maxItems": 50
        },
        "contact_email": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 254,
              "format": "email"
            },
            {
              "type": "null"
            }
          ]
        },
        "phone_number": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 1,
              "maxLength": 32
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "full_name",
        "application_reference",
        "application_status",
        "skills",
        "interests",
        "contact_email",
        "phone_number"
      ],
      "additionalProperties": false
    },
    "CandidatesResponse": {
      "type": "object",
      "properties": {
        "candidates": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/CandidateRepresentation"
          }
        },
        "withdrawn_history": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/CandidateRepresentation"
          }
        }
      },
      "required": [
        "candidates",
        "withdrawn_history"
      ],
      "additionalProperties": false
    },
    "CompanyInternshipCommand": {
      "type": "object",
      "properties": {
        "action": {
          "type": "string",
          "enum": [
            "send_for_review",
            "close"
          ]
        },
        "expected_status": {
          "type": "string",
          "enum": [
            "Draft",
            "Pending Review",
            "Published",
            "Rejected",
            "Closed"
          ]
        }
      },
      "required": [
        "action",
        "expected_status"
      ],
      "additionalProperties": false
    },
    "ApproveCommand": {
      "type": "object",
      "properties": {
        "action": {
          "type": "string",
          "enum": [
            "approve"
          ]
        },
        "review_revision": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        }
      },
      "required": [
        "action",
        "review_revision"
      ],
      "additionalProperties": false
    },
    "RejectCommand": {
      "type": "object",
      "properties": {
        "action": {
          "type": "string",
          "enum": [
            "reject"
          ]
        },
        "review_revision": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "comment": {
          "anyOf": [
            {
              "type": "string",
              "minLength": 0
            },
            {
              "type": "null"
            }
          ],
          "default": null
        }
      },
      "required": [
        "action",
        "review_revision"
      ],
      "additionalProperties": false
    },
    "ModerationCommand": {
      "oneOf": [
        {
          "$ref": "#/$defs/ApproveCommand"
        },
        {
          "$ref": "#/$defs/RejectCommand"
        }
      ]
    },
    "ModerationResult": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "action": {
          "type": "string",
          "enum": [
            "approve",
            "reject"
          ]
        },
        "resulting_status": {
          "type": "string",
          "enum": [
            "Published",
            "Rejected"
          ]
        }
      },
      "required": [
        "internship_id",
        "action",
        "resulting_status"
      ],
      "additionalProperties": false
    },
    "NotificationRepresentation": {
      "type": "object",
      "properties": {
        "notification_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "application_reference": {
          "type": "string",
          "minLength": 10,
          "maxLength": 23,
          "pattern": "^APP-[0-9]{6,19}$"
        },
        "internship_title": {
          "type": "string",
          "minLength": 1,
          "maxLength": 150
        },
        "application_details_url": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "notification_id",
        "application_reference",
        "internship_title",
        "application_details_url"
      ],
      "additionalProperties": false
    },
    "NotificationReadResult": {
      "type": "object",
      "properties": {
        "notification_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "read_at": {
          "type": "string",
          "minLength": 1,
          "format": "date-time",
          "pattern": "Z$"
        }
      },
      "required": [
        "notification_id",
        "read_at"
      ],
      "additionalProperties": false
    },
    "DashboardRepresentation": {
      "type": "object",
      "properties": {
        "applications": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/StudentApplicationRepresentation"
          }
        },
        "unread_count": {
          "type": "integer",
          "minimum": 0
        },
        "latest_unread": {
          "anyOf": [
            {
              "$ref": "#/$defs/NotificationRepresentation"
            },
            {
              "type": "null"
            }
          ]
        }
      },
      "required": [
        "applications",
        "unread_count",
        "latest_unread"
      ],
      "additionalProperties": false
    },
    "AIRecommendationRequest": {
      "type": "object",
      "properties": {
        "text": {
          "type": "string",
          "minLength": 0
        }
      },
      "required": [
        "text"
      ],
      "additionalProperties": false
    },
    "AIInternship": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "details_url": {
          "type": "string",
          "minLength": 1
        },
        "score": {
          "type": "number",
          "minimum": 0,
          "maximum": 1
        }
      },
      "required": [
        "internship_id",
        "details_url",
        "score"
      ],
      "additionalProperties": false
    },
    "AIRecommendationResponse": {
      "type": "object",
      "properties": {
        "recommended_fields": {
          "type": "array",
          "items": {
            "type": "string",
            "minLength": 1
          }
        },
        "recommended_internships": {
          "type": "array",
          "items": {
            "$ref": "#/$defs/AIInternship"
          }
        },
        "disclaimer": {
          "const": "Рекомендації згенеровані штучним інтелектом в ознайомлювальних цілях. AI не приймає рішень щодо відбору"
        },
        "catalogue_url": {
          "type": "string",
          "minLength": 1
        }
      },
      "required": [
        "recommended_fields",
        "recommended_internships",
        "disclaimer",
        "catalogue_url"
      ],
      "additionalProperties": false
    },
    "HealthResponse": {
      "type": "object",
      "properties": {
        "status": {
          "type": "string",
          "enum": [
            "ok"
          ]
        }
      },
      "required": [
        "status"
      ],
      "additionalProperties": false
    },
    "ErrorResponse": {
      "type": "object",
      "properties": {
        "code": {
          "type": "string",
          "minLength": 1
        },
        "message": {
          "type": "string",
          "minLength": 1
        },
        "field_errors": {
          "type": "array",
          "items": {
            "type": "object",
            "properties": {
              "field": {
                "type": "string",
                "minLength": 1
              },
              "message": {
                "type": "string",
                "minLength": 1
              }
            },
            "required": [
              "field",
              "message"
            ],
            "additionalProperties": false
          }
        }
      },
      "required": [
        "code",
        "message"
      ],
      "additionalProperties": false
    },
    "EmptyObject": {
      "type": "object",
      "properties": {},
      "required": [],
      "additionalProperties": false
    },
    "CatalogueQuery": {
      "type": "object",
      "properties": {
        "q": {
          "type": "string",
          "minLength": 0
        },
        "company_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        },
        "direction": {
          "type": "string",
          "minLength": 0
        },
        "technology": {
          "type": "string",
          "minLength": 0
        },
        "work_format": {
          "type": "string",
          "enum": [
            "Remote",
            "Office"
          ]
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "MyApplicationsQuery": {
      "type": "object",
      "properties": {
        "internship_id": {
          "type": "integer",
          "minimum": 1,
          "maximum": 9223372036854775807
        }
      },
      "required": [],
      "additionalProperties": false
    },
    "ApplicationDetailQuery": {
      "type": "object",
      "properties": {
        "view": {
          "type": "string",
          "enum": [
            "details",
            "resume"
          ],
          "default": "details"
        }
      },
      "required": [],
      "additionalProperties": false
    }
  }
}
```

## 4. Детальні контракти операцій

Для кожного нижче діють спільні §1, §3, §5–8. Всі успішні write-операції повертаються після підтвердженого commit; якщо state command відхилено, запис і історія незмінні. Auth/role/ownership до input validation для коректного transport за §5. Path params типи з §1; headers згідно §1; відсутній параметр явно означає «немає». Майбутні тести NOT RUN.

### API-01 — health

**GET `/health`** · phase ЛР2/3 · Public · success 200.

Технічна готовність процесу та доступність БД без діагностичних подробиць.

| Параметр | Контракт |
|---|---|
| Authentication / role | Public; без обов’язкової сесії |
| Ownership / бізнес-передумови | Немає ownership; мінімальна read-only перевірка доступності та режиму готовності, 500 при неготовності. |
| Path | немає |
| Query | немає |
| Headers | Accept optional |
| Request | немає body |
| Response | HealthResponse; explicit projection §3 |
| Помилки | 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only; без запису |
| Трасування | FR —; LR1-NFR-01/02/04; LR1-D-29/67; BR/GR: технічна операція, не продуктові BR (requirements §3/6); HL-01 NOT RUN |

```http
GET /health HTTP/1.1
Host: sim.example.org
Accept: application/json

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 20

{
  "status": "ok"
}
```

### API-02 — signup

**POST `/api/v1/auth/signup`** · phase ЛР2/3 · Public · success 201.

Самореєстрація Student або Company; Company Name тільки для Company.

| Параметр | Контракт |
|---|---|
| Authentication / role | Public; без обов’язкової сесії |
| Ownership / бізнес-передумови | Нормалізований email глобально унікальний; staff role 422; Company Name обов’язкове лише для Company. Видача токена лише після commit. |
| Path | немає |
| Query | немає |
| Headers | Content-Type: application/json; Accept optional |
| Request | SignupRequest |
| Response | AuthResponse; explicit projection §3 |
| Помилки | 409 EMAIL_CONFLICT; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-01/02: Account + Profile або Company + Session атомарно |
| Трасування | FR FR-01 FR-03; AC-10.1/10.2/10.3/10.4; LR1-AC-01/02/03/04 (public staff denial); LR1-D-04–09/32/35/38/47/64; BR/GR: BR-01, BR-04, BR-05, GR-01, GR-03, GR-04 (requirements §3/6); SG-01/02; CT-06; ERR-01 NOT RUN |

```http
POST /api/v1/auth/signup HTTP/1.1
Host: sim.example.org
Accept: application/json
Content-Type: application/json
Content-Length: 92

{
  "email": "student@example.org",
  "password": "SyntheticPass!123",
  "role": "Student"
}
```

```http
HTTP/1.1 201 Created
Cache-Control: no-store
Content-Type: application/json
Content-Length: 100

{
  "token": "<STUDENT_TOKEN>",
  "expires_at": "2026-12-02T10:00:00.000000Z",
  "role": "Student"
}
```

### API-03 — login

**POST `/api/v1/auth/login`** · phase ЛР2/3 · Public · success 200.

Вхід за обліковими даними; лише три продуктові ролі.

| Параметр | Контракт |
|---|---|
| Authentication / role | Public; без обов’язкової сесії |
| Ownership / бізнес-передумови | Невідомий email/неправильний пароль/технічний admin — однакова 401; сесія фіксована 24h; пароль не нормалізується. |
| Path | немає |
| Query | немає |
| Headers | Content-Type: application/json; Accept optional |
| Request | LoginRequest |
| Response | AuthResponse; explicit projection §3 |
| Помилки | 401 INVALID_CREDENTIALS; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | Окрема TX створення Session; токен після commit, старі сесії не анулюються |
| Трасування | FR FR-02 FR-03; AC-10.1/10.3/10.4; LR1-AC-02/03; LR1-D-08/35/38/58; BR/GR: BR-01, BR-04, BR-05, GR-01, GR-03, GR-04 (requirements §3/6); AUTH-01/02; ERR-01 NOT RUN |

```http
POST /api/v1/auth/login HTTP/1.1
Host: sim.example.org
Accept: application/json
Content-Type: application/json
Content-Length: 71

{
  "email": "student@example.org",
  "password": "SyntheticPass!123"
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 102

{
  "token": "<STUDENT_TOKEN_2>",
  "expires_at": "2026-12-02T10:00:00.000000Z",
  "role": "Student"
}
```

### API-04 — logout

**POST `/api/v1/auth/logout`** · phase ЛР2/3 · S,C,M · success 204.

Анулювати поточну сесію.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S,C,M |
| Ownership / бізнес-передумови | Поточна дійсна сесія; повтор із відкликаним токеном 401. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | без body (204); explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-10 revoke once; інші сесії незмінні |
| Трасування | FR FR-02 FR-03; AC-10.5; LR1-AC-03; LR1-D-08/35/59; BR/GR: BR-01, BR-04, BR-05, GR-01, GR-03, GR-04 (requirements §3/6); TC-AC-10.5; ERR-01 NOT RUN |

```http
POST /api/v1/auth/logout HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 204 No Content
Cache-Control: no-store

```

### API-05 — getOwnProfile

**GET `/api/v1/students/me/profile`** · phase ЛР2/3 · S · success 200.

Прочитати власний профіль, включно з початковим незаповненим.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | ID тільки з сесії; інші ролі 403; відсутність профілю для Student — порушення інваріанта 500. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | StudentProfileResponse; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-05; AC-01.1/01.4/01.5; LR1-D-07/47; BR/GR: BR-04, GR-03 (requirements §3/6); DT-12; RB-01 NOT RUN |

```http
GET /api/v1/students/me/profile HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 133

{
  "full_name": null,
  "academic_group": null,
  "contact_email": null,
  "phone_number": null,
  "skills": [],
  "interests": []
}
```

### API-06 — patchOwnProfile

**PATCH `/api/v1/students/me/profile`** · phase ЛР2/3 · S · success 200.

Частково зберегти профіль.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Результуючі full_name/academic_group обов’язкові; omission ≠ null; непорожній valid no-op 200. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | StudentProfilePatch |
| Response | StudentProfileResponse; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR/PROFILE_INCOMPLETE; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-09 merge current; update only actual change |
| Трасування | FR FR-05; AC-01.2/01.3/01.4/01.5/01.6; LR1-AC-05/14; LR1-D-22/31/33/47/51/56/78; BR/GR: BR-04, GR-03 (requirements §3/6); PT-01–14; LWW-01/02 NOT RUN |

```http
PATCH /api/v1/students/me/profile HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>
Content-Type: application/json
Content-Length: 228

{
  "full_name": "Тестовий Студент",
  "academic_group": "ПЗ-01",
  "contact_email": "student@example.org",
  "phone_number": null,
  "skills": [
    "Python",
    "SQL"
  ],
  "interests": [
    "Backend"
  ]
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 228

{
  "full_name": "Тестовий Студент",
  "academic_group": "ПЗ-01",
  "contact_email": "student@example.org",
  "phone_number": null,
  "skills": [
    "Python",
    "SQL"
  ],
  "interests": [
    "Backend"
  ]
}
```

### API-07 — listCatalogue

**GET `/api/v1/internships`** · phase ЛР2/3 · S,C,M · success 200.

Каталог Published (у т.ч. expired); Student search/filter.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S,C,M |
| Ownership / бізнес-передумови | C/M: присутність будь-якого відомого student-only query key навіть q= →403; невідомий key 422. Student AND; empty result []. |
| Path | немає |
| Query | CatalogueQuery |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | CatalogueResponse; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only; фільтри точні/текстовий substring |
| Трасування | FR FR-06 FR-07 FR-20; AC-02.1–02.7; AC-03.1–03.6; LR1-AC-06; LR1-D-18/19/57; BR/GR: BR-01, GR-02, GR-03, GR-05, GR-06 (requirements §3/6); DT-16; CAT-01/02 NOT RUN |

```http
GET /api/v1/internships?q=Backend&technology=Python HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 361

[
  {
    "internship_id": 7,
    "company_id": 3,
    "company_name": "Навчальна компанія",
    "status": "Published",
    "deadline_expired": false,
    "title": "Backend практика",
    "technology_stack": [
      "Python",
      "SQL"
    ],
    "location": "Київ",
    "work_format": "Remote",
    "deadline": "2026-12-31"
  }
]
```

### API-08 — getInternshipDetails

**GET `/api/v1/internships/{internship_id}`** · phase ЛР2/3 · S,C,M · success 200.

Загальнодоступні для продуктових ролей деталі Published/Closed за прямим посиланням.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S,C,M |
| Ownership / бізнес-передумови | Draft/Rejected/Pending 404 у цьому контексті навіть власнику; окремі management/review endpoints. Student отримує can_apply та причину; C/M обидва ключі відсутні. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | InternshipDetails; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only; серверний час і pair guard |
| Трасування | FR FR-08 FR-09 FR-20; AC-04.1–04.5; AC-02.4; LR1-D-53/57/48; BR/GR: BR-01, BR-03, GR-02, GR-03, GR-05 (requirements §3/6); DT-10; RB-02 NOT RUN |

```http
GET /api/v1/internships/7 HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 638

{
  "internship_id": 7,
  "company_id": 3,
  "company_name": "Навчальна компанія",
  "status": "Published",
  "deadline_expired": false,
  "title": "Backend практика",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "location": "Київ",
  "work_format": "Remote",
  "deadline": "2026-12-31",
  "direction": "Backend",
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "can_apply": true,
  "apply_block_reason": null
}
```

### API-09 — createApplication

**POST `/api/v1/internships/{internship_id}/applications`** · phase ЛР2/3 · S · success 201.

Створити нову Draft або одразу Submitted.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Internship Published (Closed→409; інші private→404); deadline inclusive Kyiv; немає blocking pair; student_id із сесії, profile не guard. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | ApplicationCreate |
| Response | StudentApplicationRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 APPLY_CLOSED/APPLY_EXPIRED/APPLY_ACCEPTED/APPLY_ACTIVE; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-03: Application+initial history, reference generated; submitted_at тільки Submitted |
| Трасування | FR FR-09 FR-10 FR-11 FR-27 FR-20; AC-04.2/05.1–05.4/05.6; LR1-AC-07/13; LR1-D-10/14/39/43/47/48/57/68; BR/GR: BR-02, BR-03, BR-06, BR-08, GR-02, GR-04, GR-07 (requirements §3/6); CT-01/05; DT-10; AT-01 NOT RUN |

```http
POST /api/v1/internships/7/applications HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>
Content-Type: application/json
Content-Length: 31

{
  "initial_status": "Draft"
}
```

```http
HTTP/1.1 201 Created
Cache-Control: no-store
Content-Type: application/json
Content-Length: 229

{
  "application_reference": "APP-000021",
  "application_status": "Draft",
  "internship_id": 7,
  "internship_title": "Backend практика",
  "company_name": "Навчальна компанія",
  "submitted_at": null
}
```

### API-10 — listOwnApplications

**GET `/api/v1/students/me/applications`** · phase ЛР2/3 · S · success 200.

Власні заявки всіх статусів, опційно на конкретну Internship для recovery.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Student scope; optional internship_id — фільтр тільки власного списку, невідомий ID→[]; не підтверджує існування чужої практики. |
| Path | немає |
| Query | MyApplicationsQuery |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | StudentApplicationList; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-11 FR-13; AC-06.1/06.4–06.7; AC-05.3; LR1-D-14/48; BR/GR: BR-02, BR-03, BR-04, BR-08, GR-02, GR-04, GR-05, GR-06, GR-07 (requirements §3/6); OWN-01; REC-01 NOT RUN |

```http
GET /api/v1/students/me/applications?internship_id=7 HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 249

[
  {
    "application_reference": "APP-000021",
    "application_status": "Draft",
    "internship_id": 7,
    "internship_title": "Backend практика",
    "company_name": "Навчальна компанія",
    "submitted_at": null
  }
]
```

### API-11 — getOwnApplication

**GET `/api/v1/students/me/applications/{reference}`** · phase ЛР2/3 · S · success 200.

Деталі S11 та історія; view=resume для M01 без створення запису.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Тільки власна; view=resume для Draft, інакше 409; Draft expired/Closed читати дозволено, can_submit false; history sorted changed_at,id; відсутні candidate read rights. |
| Path | reference: Reference required |
| Query | ApplicationDetailQuery |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | StudentApplicationDetails; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT (view=resume); 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only; GET не змінює notification |
| Трасування | FR FR-12 FR-13 FR-15 FR-27 FR-20; AC-05.5/05.6; AC-06.2/06.8; LR1-D-14/39/57/59/70; BR/GR: BR-02, BR-03, BR-04, BR-06, BR-08, GR-02, GR-04, GR-05, GR-06, GR-07 (requirements §3/6); AT-01–05; NT-05; RES-01 NOT RUN |

```http
GET /api/v1/students/me/applications/APP-000021?view=resume HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 428

{
  "application_reference": "APP-000021",
  "application_status": "Draft",
  "internship_id": 7,
  "internship_title": "Backend практика",
  "company_name": "Навчальна компанія",
  "submitted_at": null,
  "history": [
    {
      "new_status": "Draft",
      "changed_at": "2026-12-01T10:00:00.000000Z",
      "initiator_role": "Student"
    }
  ],
  "can_submit": true,
  "submit_block_reason": null
}
```

### API-12 — saveExistingDraft

**POST `/api/v1/students/me/applications/{reference}/save-draft`** · phase ЛР2/3 · S · success 200.

Save Existing Draft без бізнес-полів.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Тільки own Draft, у т.ч. expired/Closed; інший статус 409; тіло неприпустиме. |
| Path | reference: Reference required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | StudentApplicationRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read/guard під TX; no-op без timestamps/history; no new row |
| Трасування | FR FR-12 FR-20; AC-05.5/05.6; AC-06.2; LR1-D-14/51/57; BR/GR: BR-03, BR-04, BR-06, GR-02, GR-04 (requirements §3/6); RES-02; PT-12 NOT RUN |

```http
POST /api/v1/students/me/applications/APP-000021/save-draft HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 229

{
  "application_reference": "APP-000021",
  "application_status": "Draft",
  "internship_id": 7,
  "internship_title": "Backend практика",
  "company_name": "Навчальна компанія",
  "submitted_at": null
}
```

### API-13 — commandOwnApplication

**POST `/api/v1/students/me/applications/{reference}/status-commands`** · phase ЛР2/3 · S · success 200.

Submit Draft або Withdraw із підтвердженого UI.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | A01–04; expected_status актуальний; A01 deadline/Published/pair, A02–04 незалежно від Closed/expiry; усі інші пари 409; ціль відома, але поза дозволеними переходами ролі → 409; невідомий enum →422. |
| Path | reference: Reference required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | StudentApplicationStatusCommand |
| Response | StudentApplicationRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT/STALE_STATE/APPLY_CLOSED/APPLY_EXPIRED/APPLY_ACCEPTED/APPLY_ACTIVE (Apply codes тільки Submit); 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-04/05: conditional update + history, submitted_at once |
| Трасування | FR FR-12 FR-14 FR-27 FR-20; AC-05.5/05.6; AC-06.2/06.3/06.8; LR1-AC-13; LR1-D-12/39/43/62; BR/GR: BR-03, BR-04, BR-06, GR-02, GR-03, GR-04, GR-07 (requirements §3/6); A01–04; CT-02/03/05; STALE-01 NOT RUN |

```http
POST /api/v1/students/me/applications/APP-000021/status-commands HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>
Content-Type: application/json
Content-Length: 64

{
  "expected_status": "Draft",
  "target_status": "Submitted"
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 258

{
  "application_reference": "APP-000021",
  "application_status": "Submitted",
  "internship_id": 7,
  "internship_title": "Backend практика",
  "company_name": "Навчальна компанія",
  "submitted_at": "2026-12-01T10:05:00.000000Z"
}
```

### API-14 — listCompanyInternships

**GET `/api/v1/companies/me/internships`** · phase ЛР2/3 · C · success 200.

Власні пропозиції усіх 5 статусів.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Company з сесії; не приймати company_id filter; коментар лише Rejected (інакше ключ відсутній). |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | CompanyInternshipList; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-18; AC-07.10; LR1-D-04/53/59; BR/GR: BR-05, GR-03, GR-05, GR-06 (requirements §3/6); MGT-01 NOT RUN |

```http
GET /api/v1/companies/me/internships HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 692

[
  {
    "internship_id": 7,
    "company_id": 3,
    "company_name": "Навчальна компанія",
    "status": "Draft",
    "title": "Backend практика",
    "direction": "Backend",
    "technology_stack": [
      "Python",
      "SQL"
    ],
    "description": "Навчальна backend-практика",
    "responsibilities": "Робота з REST API",
    "requirements": "Python\nSQL",
    "places": 2,
    "location": "Київ",
    "work_format": "Remote",
    "duration": "4 тижні",
    "mentor_contact": "mentor@example.org",
    "deadline": "2026-12-31",
    "allowed_actions": [
      "edit",
      "send_for_review",
      "applications"
    ]
  }
]
```

### API-15 — createInternship

**POST `/api/v1/companies/me/internships`** · phase ЛР2/3 · C · success 201.

Створити Draft; {} допустимо.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Власна Company із сесії; optional nullable scalars, stack default []; валідність наданих значень; status/ID/system fields 422. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | InternshipCreate |
| Response | CompanyInternshipRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-06: Draft + initial history |
| Трасування | FR FR-16 FR-18 FR-27; AC-07.1/07.15; LR1-AC-09; LR1-D-20/39/49/57; BR/GR: BR-05, BR-06, GR-03, GR-04, GR-05, GR-06, GR-08 (requirements §3/6); DT-01; TX-06; ERR-01 NOT RUN |

```http
POST /api/v1/companies/me/internships HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>
Content-Type: application/json
Content-Length: 435

{
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31"
}
```

```http
HTTP/1.1 201 Created
Cache-Control: no-store
Content-Type: application/json
Content-Length: 636

{
  "internship_id": 7,
  "company_id": 3,
  "company_name": "Навчальна компанія",
  "status": "Draft",
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31",
  "allowed_actions": [
    "edit",
    "send_for_review",
    "applications"
  ]
}
```

### API-16 — getCompanyInternship

**GET `/api/v1/companies/me/internships/{internship_id}`** · phase ЛР2/3 · C · success 200.

Деталі own Internship будь-якого статусу.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Лише Company owner; 404 для чужої, навіть Published. Allowed actions обчислювані; last_rejection_comment тільки Rejected. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | CompanyInternshipRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-16 FR-18; AC-07.2/07.10/07.13; LR1-D-53/59; BR/GR: BR-05, GR-03, GR-05, GR-06, GR-08 (requirements §3/6); RB-03 NOT RUN |

```http
GET /api/v1/companies/me/internships/7 HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 636

{
  "internship_id": 7,
  "company_id": 3,
  "company_name": "Навчальна компанія",
  "status": "Draft",
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31",
  "allowed_actions": [
    "edit",
    "send_for_review",
    "applications"
  ]
}
```

### API-17 — patchCompanyInternship

**PATCH `/api/v1/companies/me/internships/{internship_id}`** · phase ЛР2/3 · C · success 200.

Редагувати дозволені бізнес-поля.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Own Draft/Rejected; валідний no-op 200; стан guard після schema; partial draft allowed. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | InternshipPatch |
| Response | CompanyInternshipRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-09 per-field LWW; не status/snapshot/history |
| Трасування | FR FR-16; AC-07.2/07.8; LR1-AC-09/14; LR1-D-20/22/51/56/77/78; BR/GR: BR-05, GR-03, GR-08 (requirements §3/6); PT-01–14; LWW-03 NOT RUN |

```http
PATCH /api/v1/companies/me/internships/7 HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>
Content-Type: application/json
Content-Length: 17

{
  "places": 3
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 636

{
  "internship_id": 7,
  "company_id": 3,
  "company_name": "Навчальна компанія",
  "status": "Draft",
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 3,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31",
  "allowed_actions": [
    "edit",
    "send_for_review",
    "applications"
  ]
}
```

### API-18 — commandCompanyInternship

**POST `/api/v1/companies/me/internships/{internship_id}/commands`** · phase ЛР2/3 · C · success 200.

Send for Review або Close.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | I01/I02/I05; expected_status перевіряється; Send completeness 12 fields, Rejected actual changes; Close Published, не змінює Applications. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | CompanyInternshipCommand |
| Response | CompanyInternshipRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT/STALE_STATE/INCOMPLETE_DRAFT/NO_CORRECTIONS; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-06; +history, review_revision++ на Send |
| Трасування | FR FR-17 FR-20 FR-27; AC-07.3/07.6–07.9; LR1-AC-08/13; LR1-D-10/13/44/54/61/77; BR/GR: BR-05, BR-06, GR-03, GR-04, GR-08 (requirements §3/6); I01/02/05; CT-05; TC-AC-07.9 NOT RUN |

```http
POST /api/v1/companies/me/internships/7/commands HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>
Content-Type: application/json
Content-Length: 63

{
  "action": "send_for_review",
  "expected_status": "Draft"
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 610

{
  "internship_id": 7,
  "company_id": 3,
  "company_name": "Навчальна компанія",
  "status": "Pending Review",
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31",
  "allowed_actions": [
    "applications"
  ]
}
```

### API-19 — listModerationQueue

**GET `/api/v1/moderation/internships`** · phase ЛР2/3 · M · success 200.

Черга лише Pending Review.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, M |
| Ownership / бізнес-передумови | Тільки Moderator; жодних даних студентів/кандидатів. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | ModeratorQueue; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-19; AC-07.11/07.14; LR1-D-53/61; BR/GR: BR-01, GR-03, GR-04, GR-06, GR-08 (requirements §3/6); MOD-01 NOT RUN |

```http
GET /api/v1/moderation/internships HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <MODERATOR_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 614

[
  {
    "internship_id": 7,
    "company_name": "Навчальна компанія",
    "status": "Pending Review",
    "review_revision": 1,
    "title": "Backend практика",
    "direction": "Backend",
    "technology_stack": [
      "Python",
      "SQL"
    ],
    "description": "Навчальна backend-практика",
    "responsibilities": "Робота з REST API",
    "requirements": "Python\nSQL",
    "places": 2,
    "location": "Київ",
    "work_format": "Remote",
    "duration": "4 тижні",
    "mentor_contact": "mentor@example.org",
    "deadline": "2026-12-31"
  }
]
```

### API-20 — getModerationInternship

**GET `/api/v1/moderation/internships/{internship_id}`** · phase ЛР2/3 · M · success 200.

Деталі для модерації.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, M |
| Ownership / бізнес-передумови | Лише Pending Review; будь-який інший стан 404 тут, включно з Published (загальні деталі через API-08). |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | ModeratorReviewRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only |
| Трасування | FR FR-19; AC-07.11/07.12; LR1-D-53/61; BR/GR: BR-01, GR-03, GR-04, GR-06, GR-08 (requirements §3/6); MOD-02 NOT RUN |

```http
GET /api/v1/moderation/internships/7 HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <MODERATOR_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 568

{
  "internship_id": 7,
  "company_name": "Навчальна компанія",
  "status": "Pending Review",
  "review_revision": 1,
  "title": "Backend практика",
  "direction": "Backend",
  "technology_stack": [
    "Python",
    "SQL"
  ],
  "description": "Навчальна backend-практика",
  "responsibilities": "Робота з REST API",
  "requirements": "Python\nSQL",
  "places": 2,
  "location": "Київ",
  "work_format": "Remote",
  "duration": "4 тижні",
  "mentor_contact": "mentor@example.org",
  "deadline": "2026-12-31"
}
```

### API-21 — moderateInternship

**POST `/api/v1/moderation/internships/{internship_id}/commands`** · phase ЛР2/3 · M · success 200.

Approve/Reject; суворий union команд.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, M |
| Ownership / бізнес-передумови | Спеціальний guard §5: validate revision before scoped lookup, known cycle stale 409; no known cycle 404; тільки Pending matching revision. Reject optional comment≤500; Approve comment forbidden. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | ModerationCommand |
| Response | ModerationResult; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STALE_REVIEW; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-06/07: status + history; reject snapshot/comment atomic |
| Трасування | FR FR-19 FR-27; AC-07.4/07.5/07.11–07.14; LR1-D-44/50/59/61; BR/GR: BR-01, BR-06, GR-03, GR-04, GR-06, GR-08 (requirements §3/6); CT-07/08; MOD-03/04 NOT RUN |

```http
POST /api/v1/moderation/internships/7/commands HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <MODERATOR_TOKEN>
Content-Type: application/json
Content-Length: 49

{
  "action": "approve",
  "review_revision": 1
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 82

{
  "internship_id": 7,
  "action": "approve",
  "resulting_status": "Published"
}
```

### API-22 — listCandidates

**GET `/api/v1/companies/me/internships/{internship_id}/candidates`** · phase ЛР2/3 · C · success 200.

Основний список кандидатів та окрема read-only Withdrawn history.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Own Internship всіх станів; Draft Application приховані; рівно 7 полів на кожен row, актуальний Profile. Main [] ⇒ Empty State навіть з історією. |
| Path | internship_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | CandidatesResponse; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only consistent projection |
| Трасування | FR FR-21; AC-08.1/08.4/08.6; LR1-AC-10/11; LR1-D-11/15/47; BR/GR: BR-05, GR-03, GR-05, GR-06 (requirements §3/6); TC-AC-08.6; PRIV-01 NOT RUN |

```http
GET /api/v1/companies/me/internships/7/candidates HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 384

{
  "candidates": [
    {
      "full_name": "Тестовий Студент",
      "application_reference": "APP-000021",
      "application_status": "Submitted",
      "skills": [
        "Python",
        "SQL"
      ],
      "interests": [
        "Backend"
      ],
      "contact_email": "student@example.org",
      "phone_number": null
    }
  ],
  "withdrawn_history": []
}
```

### API-23 — commandCandidate

**POST `/api/v1/companies/me/internships/{internship_id}/candidates/{reference}/status-commands`** · phase ЛР2/3 · C · success 200.

Виконати дозволену команду відбору кандидата.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, C |
| Ownership / бізнес-передумови | Own Internship + reference на не-Draft application саме цієї Internship; foreign/mismatch/Draft 404; A05–09, expected_status; Withdrawn/terminal 409; Closed/expired не блокують. |
| Path | internship_id: PositiveInt required, reference: Reference required |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | CompanyApplicationStatusCommand |
| Response | CandidateRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 409 STATE_CONFLICT/STALE_STATE; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-05/08: status + history + unique notification при Accept |
| Трасування | FR FR-22 FR-23 FR-27 FR-20; AC-08.2–08.5/08.7/08.8; LR1-AC-12/13; LR1-D-10/40/62; BR/GR: BR-05, BR-06, GR-03, GR-04, GR-07 (requirements §3/6); A05–09; CT-03; NT-01/02; PRIV-02 NOT RUN |

```http
POST /api/v1/companies/me/internships/7/candidates/APP-000021/status-commands HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <COMPANY_TOKEN>
Content-Type: application/json
Content-Length: 67

{
  "expected_status": "Interview",
  "target_status": "Accepted"
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 274

{
  "full_name": "Тестовий Студент",
  "application_reference": "APP-000021",
  "application_status": "Accepted",
  "skills": [
    "Python",
    "SQL"
  ],
  "interests": [
    "Backend"
  ],
  "contact_email": "student@example.org",
  "phone_number": null
}
```

### API-24 — getDashboard

**GET `/api/v1/students/me/dashboard`** · phase ЛР2/3 · S · success 200.

Короткий підсумок, count та latest unread.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Власні записи; latest created_at,id DESC; count=0 ⇒ latest=null. Немає notification center. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | DashboardRepresentation; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; застосовні transport §5 |
| TX / DB effects | Read-only; consistent snapshot |
| Трасування | FR FR-13 FR-23; AC-06.9/08.8; LR1-D-16/59; BR/GR: BR-02, BR-04, GR-04, GR-05, GR-06 (requirements §3/6); NT-03–05 NOT RUN |

```http
GET /api/v1/students/me/dashboard HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 562

{
  "applications": [
    {
      "application_reference": "APP-000021",
      "application_status": "Accepted",
      "internship_id": 7,
      "internship_title": "Backend практика",
      "company_name": "Навчальна компанія",
      "submitted_at": "2026-12-01T10:05:00.000000Z"
    }
  ],
  "unread_count": 1,
  "latest_unread": {
    "notification_id": 4,
    "application_reference": "APP-000021",
    "internship_title": "Backend практика",
    "application_details_url": "/api/v1/students/me/applications/APP-000021"
  }
}
```

### API-25 — markNotificationRead

**POST `/api/v1/students/me/notifications/{notification_id}/mark-read`** · phase ЛР2/3 · S · success 200.

Явно позначити повідомлення прочитаним при переході з банера.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Owner через Application; повтор 200 з тим самим read_at; звичайний GET не змінює. |
| Path | notification_id: PositiveInt required |
| Query | немає |
| Headers | Authorization: Bearer; Accept optional |
| Request | немає body |
| Response | NotificationReadResult; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 404 NOT_FOUND; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 500 COMMIT_OUTCOME_UNKNOWN лише при непідтвердженому write commit; застосовні transport §5 |
| TX / DB effects | TX-10 set read_at once |
| Трасування | FR FR-23; AC-08.8; LR1-AC-12; LR1-D-16/52/59; BR/GR: GR-04 (requirements §3/6); NT-05–07 NOT RUN |

```http
POST /api/v1/students/me/notifications/4/mark-read HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>

```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 70

{
  "notification_id": 4,
  "read_at": "2026-12-01T10:10:00.000000Z"
}
```

### API-26 — recommendInternships

**POST `/api/v1/students/me/ai/recommendations`** · phase ЛР4 · S · success 200.

Рекомендаційний запит provider-independent, ЛР4.

| Параметр | Контракт |
|---|---|
| Authentication / role | Bearer, S |
| Ownership / бізнес-передумови | Тільки Student; trim nonblank ≤2000; профіль skills/interests із сесії, allowlist/masking; recheck Published + deadline перед відповіддю; malformed provider response 503. |
| Path | немає |
| Query | немає |
| Headers | Authorization: Bearer; Content-Type: application/json; Accept optional |
| Request | AIRecommendationRequest |
| Response | AIRecommendationResponse; explicit projection §3 |
| Помилки | 401 AUTH_REQUIRED; 403 ROLE_FORBIDDEN; 422 VALIDATION_ERROR; 500 INTERNAL_ERROR/CLOCK_UNSAFE; 503 AI_UNAVAILABLE/AI_INVALID_RESPONSE; застосовні transport §5 |
| TX / DB effects | Read-only DB snapshots; зовнішній виклик поза TX; no writes |
| Трасування | FR FR-24 FR-25 FR-26; AC-09.1–09.10; LR1-AC-15; LR1-D-18/57/63; BR/GR: BR-09, GR-02, GR-03, GR-04, GR-06 (requirements §3/6); AI-P01/02; AI-01–05 NOT RUN |

```http
POST /api/v1/students/me/ai/recommendations HTTP/1.1
Host: sim.example.org
Accept: application/json
Authorization: Bearer <STUDENT_TOKEN>
Content-Type: application/json
Content-Length: 65

{
  "text": "Хочу розвиватися у Python backend"
}
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json
Content-Length: 452

{
  "recommended_fields": [
    "Backend Development"
  ],
  "recommended_internships": [
    {
      "internship_id": 7,
      "details_url": "/api/v1/internships/7",
      "score": 0.85
    }
  ],
  "disclaimer": "Рекомендації згенеровані штучним інтелектом в ознайомлювальних цілях. AI не приймає рішень щодо відбору",
  "catalogue_url": "/api/v1/internships"
}
```

### 4.27. Додаткові гілки (приклади тих самих API, не нові endpoints)

Company Signup API-02, POST `/api/v1/auth/signup`, без Authorization, Content-Type application/json:

```json
{
  "email": "company@example.org",
  "password": "SyntheticPass!123",
  "role": "Company Representative",
  "company_name": "Навчальна компанія"
}
```

```json
{
  "token": "<COMPANY_TOKEN>",
  "expires_at": "2026-12-02T10:00:00.000000Z",
  "role": "Company Representative"
}
```

API-09 прямий Submit: `{"initial_status":"Submitted"}` → 201 з `submitted_at` рівним server now та initial history null→Submitted. API-13 Withdraw із `{"expected_status":"Under Review","target_status":"Withdrawn"}` → 200 Withdrawn. API-18 Close з `{"action":"close","expected_status":"Published"}` → 200 Closed, applications unchanged. API-21 Reject з `{"action":"reject","review_revision":1,"comment":"Уточніть вимоги"}` → 200 `{"internship_id":7,"action":"reject","resulting_status":"Rejected"}` (окрема гілка від Approve). API-26 empty response: fields=[], internships=[], точний disclaimer + catalogue_url, 200. Не вважати ці гілки окремими маршрутами.

### API-27 — triageInternship

**POST `/api/v1/companies/me/internships/{internship_id}/triage`** · FR-LR4-T01 · US-LR4-C01 · AC-LR4-C01.1–10. У INT-04 працюють base та agent із disabled або mock. Загальні помилки §5. Транспорт перевіряється першим (PositiveInt у межах API-16, без тіла і query), далі Bearer, Company Representative, доступ до власної практики.

Десять публічних полів незмінні. Обмеження OpenAPI враховують порожній selected_card_ids та дві спроби агента. У першій відповіді дозволено finish або lookup_card, у другій лише finish. За повторної дії чи помилки схеми повернути invalid_output. Помилка після передачі картки не прибирає її з retrieved_card_ids. Деталі спроб, prompt_version і actions залишаються всередині сервісу.

401 за відсутньої, недійсної чи простроченої сесії, 403 за іншої ролі, 422 за невалідного ID, непорожнього body або query, 404 з однаковою відповіддю для невідомої та чужої практики будь-якого статусу. До успішної перевірки ролі, параметрів та власника 0 спроб. Помилка читання БД → 500 за §5. Без write commit. Для доступної практики 200 як за успіху, так і за fallback.

```json
{
  "internship_id": 7,
  "suggestion": {
    "category": "frontend",
    "priority": "low",
    "summary": "Рамка кнопки відрізняється від макета."
  },
  "source": "mock",
  "fallback_used": false,
  "error_code": null,
  "needs_review": true,
  "selected_card_ids": ["C-FRONTEND"],
  "retrieved_card_ids": ["C-FRONTEND"],
  "provider_calls": 1,
  "latency_ms": 2
}
```

Усі ключі обов’язкові, додаткові заборонені. Сервіс формує всі поля поза suggestion.

| Поле | Інваріант |
|---|---|
| internship_id | Цілий ID знайденої власної практики |
| suggestion | Рівно category (frontend/backend/account/other), priority (low/medium/high), summary (український рядок після strip 1–160), без приведення типів |
| source | mock при успіху або rule_based при fallback. llm не входить до enum |
| fallback_used | Boolean, true рівно для rule_based |
| error_code | null при успіху, інакше disabled, timeout, invalid_output чи unavailable відповідно до AC .8 |
| needs_review | Literal true, жодних автоматичних змін |
| selected_card_ids | Base завжди повертає локальний Top-2 за AC .6, включно з disabled. Agent завжди [] навіть після lookup |
| retrieved_card_ids | Лише ID карток, текст яких передано в спробі, у порядку передачі. Base/mock дорівнює selected навіть за timeout. Disabled та негайний finish дають []. Agent після другого запиту містить один ID |
| provider_calls | Ціле число спроб включно зі збоями. Disabled 0, mock/base 1, mock/agent 1 або 2. Жодних retry |
| latency_ms | Невід’ємне число мс за perf_counter від входу в обробник маршруту перед перевіркою параметрів до побудови DTO включно з авторизацією, БД та сервісом, без серіалізації HTTP і транспорту |

Дозволені ID C-ACCOUNT, C-BACKEND, C-FRONTEND, C-OTHER без дублікатів. Disabled в обох алгоритмах → rule_based, true, disabled, 0 спроб і retrieved_card_ids=[]. Для порожньої чернетки правила за AC .5, у mock сценарій має передбачати таку саму пораду. Семантична незгода сама по собі не запускає fallback. Дії агента до відповіді не включаються. Жодних змін статусу, опису, пріоритету чи інших даних.

## 5. Помилки, транспорт, порядок перевірок

### 5.1. Framework strategy (DESIGN, NOT RUN)

FastAPI зазвичай сам парсить/валідує оголошені параметри й body та генерує `RequestValidationError`. Це не гарантує бажаний порядок і стандартні details можуть містити raw input. Для захищених маршрутів план: middleware/ASGI обмежує розмір і transport (400 malformed JSON, 415 media type, 413 size; 405 unmatched method; 404 unmatched route), JSON parser відхиляє duplicate keys, non-finite NaN/Infinity. Немає довільної відповіді з сирим тілом. Парсинг синтаксису відокремлений від domain/schema validation. Для routed коректного HTTP отримати `Request` та сирі path/query/body; не декларувати типізоване body як автоматичну pre-validation там, де треба scoped authorization. Authentication dependency лише читає Bearer/сесію й роль; service визначає ownership/read context (re-read у write TX), тільки потім явний Pydantic validation `strict` та allowlist, mapping `model_fields_set` для PATCH. Не зберігати raw body у логах, не echo raw `input`, використовувати whitelist безпечних імен полів (невідомі/секретні ключі → загальна помилка). Для дат вручну перевірити string shape/календар, для integer body перевірити raw parsed type (bool, float, str відхиляти). Query/path decimal parsing окремий від JSON strict. Якщо path identifier синтаксично невалідний, lookup неможливий: auth/role → 422 identifier, не гарантувати 404 для неможливого lookup. Для C/M на catalogue рольовий guard presence recognized student-only params до query validation. Для moderation спеціальна політика §5.3. На public Signup/Login authentication/ownership відсутні; schema перед lookup. Якщо HTTP server сам відхилив framing/request-target, власний JSON envelope не гарантований. Не обіцяти універсальний пріоритет для parser/proxy failures або invalid identifier.

Після auth/role/scoped lookup, input validation, guard в атомарній TX, conditional update; при clock anomaly fail closed, див. requirements §6.11. Для read scoped lookup і projection в одному узгодженому snapshot. Для write auth/role та ownership актуалізуються в TX (перевірка session validity на момент authorization і повторна перед write, якщо потрібно; не утримувати DB lock під зовнішній AI/KDF). Exception handlers для domain exceptions, Starlette HTTPException, RequestValidationError, transport/SQLite; усі sanitized. При прямому Request FastAPI не документує raw body автоматично: у ЛР2 потрібні explicit OpenAPI metadata та schema declarations для Swagger UI (без дублювання правил); не створено OpenAPI на цьому етапі. Підтвердження пріоритету — майбутні комбіновані тести ERR-P01..P06. Джерела: [FastAPI — Using Request directly](https://fastapi.tiangolo.com/advanced/using-request-directly/), [Handling errors](https://fastapi.tiangolo.com/tutorial/handling-errors/). Розміри transport — design, не нова бізнес-вимога; exact limit/ASGI behavior перевірити при реалізації.

### 5.2. Єдиний ErrorResponse

`code`, `message` обов’язкові, `field_errors` optional array (тільки safe field names, no raw values; unknown key не echo). Однакові 404 body, 403 без resource details; login/duplicate signup не розкривають акаунт, але 409 залишає account enumeration risk. Помилки state/domain не мутують дані; при підтвердженій DB failure rollback, при unknown commit немає гарантії, див. §8. 503 тільки AI (включно з невалідною зовнішньою відповіддю). HTTP status і `code` не залежать від тексту SQL exception; integrity conflict → 409 лише після підтвердження відомого domain invariant. Transport error до routing може мати server-native body. Усі операції, навіть без оголошених query/body, можуть повертати 422 за невідомі query keys або неприпустиме тіло; помилки transport спільні для всіх операцій, а не дублюються в кожному рядку.

| HTTP | code | message | Причина / тест |
|---|---|---|---|
| 400 | `MALFORMED_JSON` | Некоректний формат JSON | транспорт, синтаксис/duplicate keys, до бізнес-перевірок; ERR-MALFORMED_JSON NOT RUN |
| 405 | `METHOD_NOT_ALLOWED` | Метод недоступний | маршрут існує, метод не підтримується; Allow header; ERR-METHOD_NOT_ALLOWED NOT RUN |
| 413 | `PAYLOAD_TOO_LARGE` | Запит завеликий | обмеження на транспорті; початковий проєктний ліміт 256 KiB body, перевірити; ERR-PAYLOAD_TOO_LARGE NOT RUN |
| 415 | `UNSUPPORTED_MEDIA_TYPE` | Непідтримуваний формат даних | JSON body потребує application/json (UTF-8); ERR-UNSUPPORTED_MEDIA_TYPE NOT RUN |
| 401 | `AUTH_REQUIRED` | Потрібна автентифікація | відсутня, прострочена, відкликана або невідома сесія; WWW-Authenticate: Bearer; ERR-AUTH_REQUIRED NOT RUN |
| 401 | `INVALID_CREDENTIALS` | Не вдалося увійти | невірні credentials або не продуктова роль; ERR-INVALID_CREDENTIALS NOT RUN |
| 403 | `ROLE_FORBIDDEN` | Дія недоступна | не дозволено ролі; student-only filters; ERR-ROLE_FORBIDDEN NOT RUN |
| 404 | `NOT_FOUND` | Ресурс не знайдено | невідомий/чужий/недоступний, той самий формат; ERR-NOT_FOUND NOT RUN |
| 409 | `EMAIL_CONFLICT` | Не вдалося зареєструватися | нормалізований email зайнятий; без details; ERR-EMAIL_CONFLICT NOT RUN |
| 409 | `STATE_CONFLICT` | Дія недоступна | недозволений/повторний перехід, forbidden edit/resume/save; ERR-STATE_CONFLICT NOT RUN |
| 409 | `STALE_STATE` | Дія недоступна | expected_status mismatch; ERR-STALE_STATE NOT RUN |
| 409 | `STALE_REVIEW` | Дія недоступна | відомий минулий цикл, без поточного статусу/власника; ERR-STALE_REVIEW NOT RUN |
| 409 | `INCOMPLETE_DRAFT` | Заповніть та перевірте обов’язкові поля | валідна Send команда, неповний persisted draft; safe field_errors; ERR-INCOMPLETE_DRAFT NOT RUN |
| 409 | `NO_CORRECTIONS` | Спочатку збережіть виправлення | Rejected snapshot unchanged; ERR-NO_CORRECTIONS NOT RUN |
| 409 | `APPLY_CLOSED` | Практику закрито | Closed; ERR-APPLY_CLOSED NOT RUN |
| 409 | `APPLY_EXPIRED` | Дедлайн минув | expired Published; ERR-APPLY_EXPIRED NOT RUN |
| 409 | `APPLY_ACCEPTED` | Заявку вже прийнято | own Accepted blocking; ERR-APPLY_ACCEPTED NOT RUN |
| 409 | `APPLY_ACTIVE` | Активна заявка існує | own active blocking, виключити той самий Draft при Submit; ERR-APPLY_ACTIVE NOT RUN |
| 422 | `VALIDATION_ERROR` | Некоректні вхідні дані | schema/тип/unknown/empty patch; safe field errors; ERR-VALIDATION_ERROR NOT RUN |
| 422 | `PROFILE_INCOMPLETE` | Заповніть обов’язкові поля профілю | результуючий profile incomplete; ERR-PROFILE_INCOMPLETE NOT RUN |
| 500 | `INTERNAL_ERROR` | Внутрішня помилка системи | підтверджена невдача/DB busy/constraint bug; без SQL; ERR-INTERNAL_ERROR NOT RUN |
| 500 | `COMMIT_OUTCOME_UNKNOWN` | Не вдалося підтвердити результат операції. Перевірте актуальний стан перед повторенням. | не гарантувати rollback; див. §8; ERR-COMMIT_OUTCOME_UNKNOWN NOT RUN |
| 500 | `CLOCK_UNSAFE` | Тимчасово неможливо безпечно виконати операцію | виявлена істотна часова аномалія; ERR-CLOCK_UNSAFE NOT RUN |
| 503 | `AI_UNAVAILABLE` | Рекомендації недоступні | provider timeout/unavailable; ERR-AI_UNAVAILABLE NOT RUN |
| 503 | `AI_INVALID_RESPONSE` | Рекомендації недоступні | invalid provider response; fail closed; ERR-AI_INVALID_RESPONSE NOT RUN |

### 5.3. Moderator existence probing — погоджений виняток

Approve/Reject: authentication/role → validate identifier та review_revision (required strict int ≥1) і command schema (включно з Reject comment) → BEGIN IMMEDIATE → scoped check. Порахувати успішні history events з new_status=Pending Review для цієї Internship у committed ID order; ordinal = review_revision, перевірка invariant count == current revision. Missing resource або revision, яка ніколи не існувала (включно з Draft без циклів), однакова 404. Якщо revision фактично існувала і не є поточним Pending Review cycle (попередній ordinal або matching ordinal але статус уже не Pending) → 409 STALE_REVIEW, generic message без private data. Якщо current Pending та matching ordinal → дозволений I03/I04, conditional update, history, snapshot/comment в TX. Пошкоджена history/revision consistency → 500 без подробиць. Валідна невідома майбутня revision → 404 незалежно від статусу, не відрізняти від відсутньої Internship. За invalid revision/shape →422 без lookup; роль/сесія першими. Звичайний GET review тільки Pending; загальний GET Published/Closed окремо; Draft/Rejected private. Історія підтверджує існування циклу, не факт, що конкретний Moderator його бачив; 409 все ще дозволяє probing відомих циклів. Не вводити review token/таблицю grants. LR1-D-81, CH-30.

### 5.4. Конкретні негативні приклади (HTTP body/response)

**API-02 duplicate email**

```http
HTTP/1.1 409 Conflict
Content-Type: application/json
Cache-Control: no-store
Content-Length: 97

{
  "code": "EMAIL_CONFLICT",
  "message": "Не вдалося зареєструватися"
}
```

**API-03 wrong password**

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json
Cache-Control: no-store
Content-Length: 84

{
  "code": "INVALID_CREDENTIALS",
  "message": "Не вдалося увійти"
}
```

**API-04 повтор Logout**

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json
Cache-Control: no-store
WWW-Authenticate: Bearer
Content-Length: 91

{
  "code": "AUTH_REQUIRED",
  "message": "Потрібна автентифікація"
}
```

**API-06 {"skills":null}**

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/json
Cache-Control: no-store
Content-Length: 202

{
  "code": "VALIDATION_ERROR",
  "message": "Некоректні вхідні дані",
  "field_errors": [
    {
      "field": "skills",
      "message": "Потрібен список"
    }
  ]
}
```

**API-09 Closed**

```http
HTTP/1.1 409 Conflict
Content-Type: application/json
Cache-Control: no-store
Content-Length: 76

{
  "code": "APPLY_CLOSED",
  "message": "Практику закрито"
}
```

**API-13 expected Under Review, actual Interview**

```http
HTTP/1.1 409 Conflict
Content-Type: application/json
Cache-Control: no-store
Content-Length: 71

{
  "code": "STALE_STATE",
  "message": "Дія недоступна"
}
```

**API-17 {"places":true}**

```http
HTTP/1.1 422 Unprocessable Content
Content-Type: application/json
Cache-Control: no-store
Content-Length: 224

{
  "code": "VALIDATION_ERROR",
  "message": "Некоректні вхідні дані",
  "field_errors": [
    {
      "field": "places",
      "message": "Потрібне додатне ціле число"
    }
  ]
}
```

**API-18 incomplete saved Draft**

```http
HTTP/1.1 409 Conflict
Content-Type: application/json
Cache-Control: no-store
Content-Length: 240

{
  "code": "INCOMPLETE_DRAFT",
  "message": "Заповніть та перевірте обов’язкові поля",
  "field_errors": [
    {
      "field": "deadline",
      "message": "Обов’язкове поле"
    }
  ]
}
```

**API-21 review_revision=1, current=2**

```http
HTTP/1.1 409 Conflict
Content-Type: application/json
Cache-Control: no-store
Content-Length: 72

{
  "code": "STALE_REVIEW",
  "message": "Дія недоступна"
}
```

**API-21 unknown revision or never-reviewed**

```http
HTTP/1.1 404 Not Found
Content-Type: application/json
Cache-Control: no-store
Content-Length: 76

{
  "code": "NOT_FOUND",
  "message": "Ресурс не знайдено"
}
```

**API-22 foreign internship**

```http
HTTP/1.1 404 Not Found
Content-Type: application/json
Cache-Control: no-store
Content-Length: 76

{
  "code": "NOT_FOUND",
  "message": "Ресурс не знайдено"
}
```

**API-23 confirmed DB lock timeout**

```http
HTTP/1.1 500 Internal Server Error
Content-Type: application/json
Cache-Control: no-store
Content-Length: 95

{
  "code": "INTERNAL_ERROR",
  "message": "Внутрішня помилка системи"
}
```

**API-23 uncertain commit**

```http
HTTP/1.1 500 Internal Server Error
Content-Type: application/json
Cache-Control: no-store
Content-Length: 218

{
  "code": "COMMIT_OUTCOME_UNKNOWN",
  "message": "Не вдалося підтвердити результат операції. Перевірте актуальний стан перед повторенням."
}
```

**API-26 malformed provider**

```http
HTTP/1.1 503 Service Unavailable
Content-Type: application/json
Cache-Control: no-store
Content-Length: 97

{
  "code": "AI_INVALID_RESPONSE",
  "message": "Рекомендації недоступні"
}
```

## 6. PATCH та state commands

Нормативні таблиці omission/null/empty у requirements §6.4. API не дублює альтернативні правила. У прикладах нижче profile уже full_name/group валідні; Internship own Draft/Rejected; якщо ресурс в іншому стані — valid patch 409. Порядок §5.

| Приклад JSON | Результат |
|---|---|
| `{"skills":["Python"]}` | 200, змінює лише skills; omission залишає решту |
| `{"contact_email":null}` | 200 очистити contact_email |
| `{"full_name":null}` | 422, жодних змін |
| `{"skills":[]}` | 200 очистити список |
| `{"skills":null}` | 422, array non-null |
| `{"phone_number":"  "}` | 200 →null; якщо вже null, no-op |
| `{"academic_group":" "}` | 422, required |
| `{"skills":["Python"," python "]}` | 200 ["Python"], first occurrence |
| `{"unknown":1}` | 422, unknown key без echo |
| `{"student_id":2}` / `{"company_id":3}` | 422, system field |
| `{"status":"Published"}` | 422, status only command |
| `{}` | 422 PATCH; Create Internship {} допустимо |
| `{"places":null,"technology_stack":[]}` | 200 очистити Draft/Rejected; Send →409 incomplete |
| `{"places":true}` / `{"places":2.0}` / `{"places":"2"}` | 422 strict integer |
| `{"title":"Нова назва","places":0}` | 422 atomic, title незмінний |
| `{"title":" Backend практика "}` за persisted title Backend практика | 200 no-op, updated_at/history/snapshot unchanged |
| `{"title":"Інша"}` на чужий ID | 404, без field details |
| profile початковий null/null, `{"skills":[]}` | 422 результуючий профіль неповний |
| 2 parallel PATCH різних полів: `{"places":3}` і `{"title":"Нова"}` | за успіху обох — обидві зміни, reread current in TX |
| 2 parallel PATCH одного поля: `{"places":3}` і `{"places":4}` | останній committed wins; не optimistic versioning |

LWW (D-79): reread current under BEGIN IMMEDIATE, merge only fields present (model_fields_set), validate resultant, commit atomically. Same-field stale form може перезаписати попередню зміну; клієнт надсилає лише edited fields, без гарантії захисту від full stale form. Status command guards unaffected. Race Send vs PATCH: Send wins → valid PATCH 409; PATCH wins → Send validates persisted data. No-op не оновлює timestamps і не створює correction snapshot.

### 6.1. Матриці команд — тільки дозволені пари

Джерело requirements §6.2; перевіряються всі 49+25 клітинок. API-13 Student A01–04; API-23 Company A05–09; target_status known enum, усі інші пари/ролі в межах дозволеної операції 409 (а відсутня роль на route 403; Company Draft 404); unknown status/expected_status omitted →422. expected_status mismatch →409 STALE_STATE. No same-state success. API-18 Company send_for_review (Draft/Rejected→Pending Review), close (Published→Closed); expected_status required, 409 mismatch. API-21 approve/reject fixed target, review_revision guard; не приймає target status чи expected_status у payload. 404 виняток для never-reviewed/unknown cycle (§5.3). Створення initial events поза матрицями, не нові переходи.

| Application from | target | role | API | ID |
|---|---|---|---|---|
| Draft | Submitted | Student | API-13 | A01 |
| Submitted | Withdrawn | Student | API-13 | A02 |
| Under Review | Withdrawn | Student | API-13 | A03 |
| Interview | Withdrawn | Student | API-13 | A04 |
| Submitted | Under Review | Company | API-23 | A05 |
| Under Review | Interview | Company | API-23 | A06 |
| Under Review | Rejected | Company | API-23 | A07 |
| Interview | Accepted | Company | API-23 | A08 |
| Interview | Rejected | Company | API-23 | A09 |

| Internship from | target | role | API | ID |
|---|---|---|---|---|
| Draft | Pending Review | Company | API-18 | I01 |
| Rejected | Pending Review | Company | API-18 | I02 |
| Pending Review | Published | Moderator | API-21 | I03 |
| Pending Review | Rejected | Moderator | API-21 | I04 |
| Published | Closed | Company | API-18 | I05 |

## 7. Операційні часові та security правила

- Clock anomaly: фактичний UTC не clamped; monotonic elapsed для in-process detection, tolerance 1s design. При істотній виявленій аномалії protected API, де session/time correctness неможлива, fail closed 500 CLOCK_UNSAFE до controlled recovery; не створювати сесії/time-dependent writes, у т.ч. Signup/Login. Після підтвердження clock correction, до reopening API технічно revoke active sessions; не продуктовий endpoint. Не гарантувати detection across restart; startup check/operator control, no durable clock service. Actual event order history by committed ID, UI changed_at,id. Tests CLK-01/02 NOT RUN.
- Backup restore: isolated test restore не змінює робочу DB/session. Promotion відновленої DB offline, revoke all restored sessions before serving; verify integrity and ACL; daily 7 copies; expired/revoked session cleanup після 7 діб (від expiry/revocation, maintenance only; clock healthy). Жоден GET не cleanup. NFR-05, D-75/84, backup tests NOT RUN.
- Authenticated protected role derived from session/account, never request role. Не розкривати token digest/password hash/snapshot/login email/чужі contacts; whitelist candidate contact_email/phone_number — дозволені лише own company AC-08.1, не загальна заборона потрібного read model. AI outbound payload не містить контактів/повного профілю; sanitize text/skills/interests та передані текстові описи, no mentor_contact; не логувати raw payload. Маскування не гарантує всі PII. Provider response: invalid structure/score/nonexistent/hallucinated identifier →503 AI_INVALID_RESPONSE, не pass-through; валідна рекомендація, що стала expired/Closed під час виклику → відфільтрувати при recheck; empty valid 200. No write capability. Зовнішній provider не в TX і не core dependency. ЛР4 deferred.

## 8. Невідомий commit outcome і recovery

Підтверджена відмова до commit → rollback / domain or INTERNAL_ERROR. Невизначений результат commit → 500 COMMIT_OUTCOME_UNKNOWN, safe message §5, без token/resource assertion, без blind write retry. Втрата HTTP response після успішного commit — мережевий збій, сервер не може гарантувати клієнту доставку 200/201; клієнт сприймає як невідомий результат, повторно читає. Не гарантувати exactly-once довільних повторених запитів, немає idempotency keys/operation table. Retry у Data Layer дозволений лише до фактичного запису при відомій невдачі acquire lock за architecture §6.3. Не автоматично повторювати мутацію навіть після read, якщо результат не доведений. Recovery не розширює RBAC.

| Write category | Read/recovery | Межі та майбутній тест |
|---|---|---|
| Signup API-02 | Не повертати непідтверджений token; звичайний Login API-03 з власними credentials, якщо вдалося — акаунт існує. Якщо не вдалося, не доводить rollback; користувач перевіряє дані та вирішує щодо нового Signup. | REC-SG: before/after commit fault; duplicate guard; NOT RUN |
| Login API-03 | Не повертати token без підтвердження; за явним рішенням користувача новий Login (нова сесія, не retry того самого write). | REC-LI: можлива невикористана сесія до expiry/cleanup; NOT RUN |
| Logout API-04 | Видалити локальний token незалежно від response; якщо token ще доступний у пам’яті до очищення, перевірка через дозволений protected GET може дати 401; не відновлювати використання token, за необхідності явно повторити revoke до очищення. | REC-LO: lost response/401; інші сесії незмінні; NOT RUN |
| Create Application API-09 | API-10?internship_id=7, власні записи, reference/status, за потреби API-11 history. | REC-CA: partial unique; match не доводить конкретний HTTP request; NOT RUN |
| Submit Draft API-13 | API-11 same reference; перевірити Submitted/подальший статус, submitted_at та history. | REC-SU: один transition, не повторювати stale expected; NOT RUN |
| Application transition API-13/23 | Student API-11 history; Company API-22 candidate row з тим самим reference та status (без history). | REC-TR: actual state може вже піти далі; не гарантує attribution; NOT RUN |
| Create Internship API-15 | API-14 власний список, потім API-16 за відомим ID. Якщо ID невідомий — перегляд власних практик, збіг полів не унікальний. | REC-CI: можливі 2 ідентичні Draft, exactly-once немає; NOT RUN |
| Internship transition API-18/21 | Company API-16; Moderator API-19/20, якщо Pending; для Published/Closed загальний API-08, Rejected private — не читати, відсутність у черзі не доводить власний Reject. | REC-IT: stale cycle; не probing blind retries; NOT RUN |
| PATCH API-06/17 | API-05/16, порівняти дозволені поля з очікуваними; concurrent write може змінити після commit. | REC-PA: LWW, no-op, no blind retry; NOT RUN |
| Mark Read API-25 | API-24 unread_count/latest; якщо треба, повторний явний Mark Read за тим самим ID (ідемпотентна доменна поведінка 200); не автоматично. | REC-MR: count може змінитися через інші Accepted, не доказ саме цього write; NOT RUN |

## 9. FR → API та межі перевірки

### 9.1. Трасування до функцій, компонентів і тестів

Таблиця є оглядом; детальна матриця — [traceability.csv](traceability.csv). Повні AC та BR/GR для кожної FR — requirements §3 (нижче витяг джерельних рядків). Тести — planned IDs, NOT RUN. UI-частина не підтверджується лише REST.

| FR | API | CLI / внутрішній механізм | UI-only частина | Майбутня перевірка | Фаза |
|---|---|---|---|---|---|
| FR-01 | API-02 | Service guards / explicit projection | S01 role fields / route | SG-01/02; CT-06; ERR-01 | ЛР2/3 |
| FR-02 | API-03, API-04 | Service guards / explicit projection | S01 login feedback | AUTH-01/02; ERR-01; TC-AC-10.5; ERR-01 | ЛР2/3 |
| FR-03 | API-02, API-03, API-04 | Service guards / explicit projection | role navigation/logout | SG-01/02; CT-06; ERR-01; AUTH-01/02; ERR-01; TC-AC-10.5; ERR-01 | ЛР2/3 |
| FR-04 | — | bootstrap/staff CLI, no REST | немає продуктового UI | CLI-01/02 | ЛР2/3 |
| FR-05 | API-05, API-06 | Service guards / explicit projection | S03 validation/confirmation | DT-12; RB-01; PT-01–14; LWW-01/02 | ЛР2/3 |
| FR-06 | API-07 | Service guards / explicit projection | S04 cards/expired/empty | DT-16; CAT-01/02 | ЛР2/3 |
| FR-07 | API-07 | Service guards / explicit projection | S04 reset/filters/count | DT-16; CAT-01/02 | ЛР2/3 |
| FR-08 | API-08 | Service guards / explicit projection | S05 details/back | DT-10; RB-02 | ЛР2/3 |
| FR-09 | API-08, API-09 | Service guards / explicit projection | disabled Apply reason | DT-10; RB-02; CT-01/05; DT-10; AT-01 | ЛР2/3 |
| FR-10 | API-09 | Service guards / explicit projection | M01 open/cancel/submit | CT-01/05; DT-10; AT-01 | ЛР2/3 |
| FR-11 | API-09, API-10 | Service guards / explicit projection | duplicate reason and reapply UI | CT-01/05; DT-10; AT-01; OWN-01; REC-01 | ЛР2/3 |
| FR-12 | API-11, API-12, API-13 | Service guards / explicit projection | Resume/Save M01 | AT-01–05; NT-05; RES-01; RES-02; PT-12; A01–04; CT-02/03/05; STALE-01 | ЛР2/3 |
| FR-13 | API-10, API-11, API-24 | Service guards / explicit projection | S02/S06 empty/summary | OWN-01; REC-01; AT-01–05; NT-05; RES-01; NT-03–05 | ЛР2/3 |
| FR-14 | API-13 | Service guards / explicit projection | M03 confirm/cancel | A01–04; CT-02/03/05; STALE-01 | ЛР2/3 |
| FR-15 | API-11 | Service guards / explicit projection | S11 history display | AT-01–05; NT-05; RES-01 | ЛР2/3 |
| FR-16 | API-15, API-16, API-17 | Service guards / explicit projection | M02 edit/save/cancel | DT-01; TX-06; ERR-01; RB-03; PT-01–14; LWW-03 | ЛР2/3 |
| FR-17 | API-18 | Service guards / explicit projection | Send disabled reason | I01/02; PT-14; ERR-INCOMPLETE_DRAFT | ЛР2/3 |
| FR-18 | API-14, API-15, API-16 | Service guards / explicit projection | S08 buttons/empty | MGT-01; DT-01; TX-06; ERR-01; RB-03 | ЛР2/3 |
| FR-19 | API-19, API-20, API-21 | Service guards / explicit projection | S10/M04 queue & confirmation | MOD-01; MOD-02; CT-07/08; MOD-03/04 | ЛР2/3 |
| FR-20 | API-07, API-08, API-09, API-11, API-12, API-13, API-18, API-23 | I05; guards create/submit; existing Draft no-op; allowed submitted workflow | Closed label and navigation | I05; CT-05; TC-AC-07.9; CLOSED-01–08 | ЛР2/3 |
| FR-21 | API-22 | Service guards / explicit projection | S09 table/empty/history | TC-AC-08.6; PRIV-01 | ЛР2/3 |
| FR-22 | API-23 | Service guards / explicit projection | S09 disabled action | A05–09; CT-03; NT-01/02; PRIV-02 | ЛР2/3 |
| FR-23 | API-23, API-24, API-25 | Service guards / explicit projection | S02 bell/banner link | A05–09; CT-03; NT-01/02; PRIV-02; NT-03–05; NT-05–07 | ЛР2/3 |
| FR-24 | API-26 | Service guards / explicit projection | S07 input/results | AI-P01/02; AI-01–05 | ЛР4 |
| FR-25 | API-26 | Service guards / explicit projection | disclaimer/manual apply | AI-P01/02; AI-01–05 | ЛР4 |
| FR-26 | API-26 | Service guards / explicit projection | fallback/empty state | AI-P01/02; AI-01–05 | ЛР4 |
| FR-LR4-T01 | API-27 | Company owner, read-only | AC-LR4-C01.1–10 | M15 | ЛР4 |
| FR-27 | API-09, API-11, API-13, API-15, API-18, API-21, API-23 | history internal TX; no separate Internship history endpoint | S11 chronological read-only | CT-01/05; DT-10; AT-01; AT-01–05; NT-05; RES-01; A01–04; CT-02/03/05; STALE-01; DT-01; TX-06; ERR-01; I01/02/05; CT-05; TC-AC-07.9; CT-07/08; MOD-03/04; A05–09; CT-03; NT-01/02; PRIV-02 | ЛР2/3 |

#### Джерельні зв’язки FR → BR/GR/AC (витяг із requirements §3; не нові правила)

**FR-01** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-12. **Трасування:** US-10; AC-10.1, AC-10.2, AC-10.4; LR1-AC-04 (заборона staff Signup). **Правила / рішення:** BR-01, GR-01, GR-04; LR1-D: 04–07,17,30,32,38,41.

**FR-02** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-12. **Трасування:** US-10; AC-10.3, AC-10.4. **Правила / рішення:** BR-01, GR-04; LR1-D: 08,17,32,35,38.

**FR-03** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-12. **Трасування:** US-10; AC-10.3, AC-10.4, AC-10.5. **Правила / рішення:** BR-01, BR-04, BR-05, GR-01, GR-03, GR-04; LR1-D: 08,22,35,37.

**FR-04** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-12. **Трасування:** US-10; AC-10.2; LR1-AC-04 (CLI). **Правила / рішення:** GR-01, BR-01; LR1-D: 09,36.

**FR-05** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-01. **Трасування:** US-01; AC-01.1, AC-01.2, AC-01.3, AC-01.4, AC-01.5, AC-01.6. **Правила / рішення:** BR-04, GR-03–05; LR1-D: 07,17,18,22,30–33,46.

**FR-06** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-02. **Трасування:** US-02; AC-02.1, AC-02.2, AC-02.3, AC-02.4, AC-02.5, AC-02.6, AC-02.7. **Правила / рішення:** BR-01, GR-02–06; LR1-D: 01,19.

**FR-07** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-03. **Трасування:** US-03; AC-03.1, AC-03.2, AC-03.3, AC-03.4, AC-03.5, AC-03.6. **Правила / рішення:** GR-02, GR-03, GR-05, GR-06; LR1-D: 18,19,33,46.

**FR-08** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-02. **Трасування:** US-04; AC-04.1, AC-04.4, AC-04.5. **Правила / рішення:** GR-02, GR-03, GR-05, BR-01; LR1-D: 10.

**FR-09** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-04. **Трасування:** US-04; AC-04.2, AC-04.3, AC-04.4. **Правила / рішення:** BR-03, GR-02–04; LR1-D: 12,22.

**FR-10** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-04. **Трасування:** US-05; AC-05.1, AC-05.2, AC-05.7, AC-05.8. **Правила / рішення:** BR-02–04, GR-02, GR-04, GR-07; LR1-D: 14,34,39,43.

**FR-11** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-04. **Трасування:** US-05; AC-05.3, AC-05.4. **Правила / рішення:** BR-03, BR-08, GR-02, GR-04, GR-07; LR1-D: 12,22,43.

**FR-12** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-04. **Трасування:** US-05, US-06; AC-05.5, AC-05.6, AC-05.7, AC-05.8, AC-06.2, AC-06.5. **Правила / рішення:** BR-03, BR-04, BR-06–08, GR-02, GR-04; LR1-D: 14,22,39.

**FR-13** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-05. **Трасування:** US-06; AC-06.1, AC-06.5, AC-06.6, AC-06.7, AC-06.9. **Правила / рішення:** BR-02, BR-04, GR-05, GR-06; LR1-D: 22,34.

**FR-14** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-06. **Трасування:** US-06; AC-06.2, AC-06.3, AC-06.4. **Правила / рішення:** BR-06–08, GR-03, GR-04, GR-07; LR1-D: 12,22,43.

**FR-15** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-05. **Трасування:** US-06; AC-06.8, AC-06.7. **Правила / рішення:** BR-04, BR-08, GR-04, GR-07, NFR-07; LR1-D: 39,40,43.

**FR-16** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-07. **Трасування:** US-07; AC-07.1, AC-07.2, AC-07.7, AC-07.15. **Правила / рішення:** BR-05, GR-03–05, GR-08; LR1-D: 04–06,10,17,20–22,30,44.

**FR-17** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-07. **Трасування:** US-07; AC-07.3, AC-07.7, AC-07.8. **Правила / рішення:** BR-05, GR-03, GR-04, GR-08; LR1-D: 13,20,22,43,44.

**FR-18** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-07. **Трасування:** US-07; AC-07.10, AC-07.13. **Правила / рішення:** BR-05, GR-03, GR-05, GR-06; LR1-D: 05,10.

**FR-19** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-09. **Трасування:** US-07; AC-07.4, AC-07.5, AC-07.11, AC-07.12, AC-07.13, AC-07.14. **Правила / рішення:** BR-01, GR-03, GR-04, GR-06, GR-08; LR1-D: 12,22,39,43,44.

**FR-20** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-07, SR-08. **Трасування:** US-04, US-05, US-07, US-08; AC-04.4, AC-05.5, AC-05.6, AC-07.6, AC-07.9, AC-08.5. **Правила / рішення:** BR-05–07, GR-04, GR-08; LR1-D: 10,12,22,43.

**FR-21** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-08. **Трасування:** US-08; AC-08.1, AC-08.4, AC-08.6, AC-08.7. **Правила / рішення:** BR-05, GR-03, GR-05, GR-06, NFR-06; LR1-D: 11,15,22,33.

**FR-22** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-08. **Трасування:** US-08; AC-08.2, AC-08.3, AC-08.5. **Правила / рішення:** BR-05–07, GR-03, GR-04, GR-07; LR1-D: 10,12,22,43.

**FR-23** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-05, SR-08. **Трасування:** US-08; AC-08.8. **Правила / рішення:** GR-04, NFR-05, NFR-07; LR1-D: 16,40.

**FR-24** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-10. **Трасування:** US-09; AC-09.1, AC-09.2, AC-09.5, AC-09.9, AC-09.10. **Правила / рішення:** BR-09, GR-02, GR-03, NFR-06; LR1-D: 18,29,30.

**FR-25** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-11. **Трасування:** US-09; AC-09.3, AC-09.4, AC-09.8, AC-09.9. **Правила / рішення:** BR-09, GR-03, GR-04; LR1-D: 29.

**FR-26** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-10, SR-11. **Трасування:** US-09; AC-09.6, AC-09.7, AC-09.8. **Правила / рішення:** BR-09, GR-04, GR-06; LR1-D: 22,29.

**FR-27** — **Джерело:** S1 §3.1, §5, §8–10; S8 для погоджених доповнень; SR-04, SR-05, SR-07, SR-08, SR-09. **Трасування:** US-05, US-06, US-07, US-08; AC-05.1, AC-05.2, AC-06.8, AC-07.1, AC-07.4, AC-07.5, AC-08.2, AC-08.3. **Правила / рішення:** BR-06–08, GR-04, NFR-05, NFR-07; LR1-D: 12,14,22,39,40,43.

### 9.2. UI критерії, які REST не доводить повністю

UI-тести окремо від API (SRS §9 / requirements §4): AC-01.2/01.6 field errors, confirm & back; AC-02.2/02.4–02.7 card rendering/labels/hidden controls; AC-03.1–03.6 input/reset/empty text; AC-04.1–04.5 display/disabled/hide/navigation; AC-05.1/05.5/05.7/05.8 modal open/cancel/return and feedback; AC-06.1–06.9 list labels, dates, actions/confirmation, empty, Dashboard and visual history; AC-07.1–07.15 forms, readonly Company ID, disabled/empty reason, queue and moderation modal/feedback; AC-08.1–08.8 candidate table/read-only/history/disabled buttons/Empty State/notification bell/banner; AC-09.1–09.10 field/results/disclaimer/indicators/link/fallback/navigation; AC-10.1–10.5 Signup role field, route/role menu/logout from all screens. Backend tests verify server rights, data and response; cannot assert actual Figma/prototype/UX rendering, accessibility, responsive, real-time UI. No full frontend mandatory for LR1, teacher adaptation remains unconfirmed. CLI verification FR-04 separate; infrastructure NFR-03,05, LR1-NFRs require deployment/maintenance checks.

## 10. Перевірка узгодженості (артефакти, не execution tests)

| Контроль | Результат та доказ |
|---|---|
| Унікальні API ID / operationId / method-path | 26/26 машинна звірка §2/4 |
| FR coverage | 27/27, §9.1 (FR-04 CLI); machine set check, не code coverage |
| Source preservation | 79/79 базових AC відповідають DOCX SRS після нормалізації пробілів та попередньої редакційної корекції AC-10.5; requirements §15 |
| HTTP example framing | 66 HTTP blocks; 50 JSON bodies checked for parseability and UTF-8 Content-Length; не фактичні HTTP calls |
| JSON schemas | 43 definitions, Draft202012Validator schema check; 55 structural validations позитивних body/response/query та негативних ErrorResponse; не Pydantic/OpenAPI/runtime, семантичні guards окремо |
| Candidate privacy | 7/7 keys schema §3 + API-22/23 examples; аналітично RBAC §4/5 |
| Status guards | 9+5 edges §6.1, повні 74 клітинки requirements §6.2; матриці не змінено |
| No GET mutations/admin routes/DELETE | §2/4, review of allowed routes; no admin product endpoints; no Application PATCH |
| TX/rollback/unknown commit | §4/8, TX-01–10 architecture; analytical, execution NOT RUN |
| AI independence | §4 API-26 та API-27 лише ЛР4, §7, без провайдера в core |
| UI/CLI verification | §9.2, FR-04 separate; HUMAN REVIEW NOT VERIFIED |
| Remaining constraints | §11, no actual FastAPI, OpenAPI, HTTP calls, Git, tests; all NOT RUN |

## 11. Gate та залишкові питання

TRACEABILITY PREPARED / HUMAN REVIEW NOT VERIFIED. Проєктні route/response naming, query limits, transport policy, explicit Pydantic validation та schema docs — DESIGN, потребують фактичної перевірки; accepted business clarifications D-79–84. OQ-17 UI accessibility/real-time interpretation; OQ-18 AI provider/masking; OQ-19 HUMAN REVIEW NOT VERIFIED; OQ-20 teacher adaptation; OQ-21/22/24 runtime SQLite, validator edge cases, KDF/lock budgets; OQ-25 clock detection tolerance/restart verification; OQ-28 actual scheduler/restore tests. Unknown commit policy approved (DEF-09 fixed in specification); remaining risk cannot guarantee exactly-once. Moderator existence probing residual, no proof of reviewer actually viewed. Account enumeration residual. No application code, executable migrations, pytest or OpenAPI; traceability.csv prepared; GitHub baseline VERIFIED (LR2-INT-02); під час цього етапу GitHub не змінено. SRS v1.2 not created.


## 12. Уточнення етапу 8 — застосовність помилок і трасування

- Код `COMMIT_OUTCOME_UNKNOWN` можливий лише при невизначеному commit фактичної write-транзакції (API-02/03/04/06/09/13/15/17/18/21/23/25; PATCH та Mark Read no-op не змінюють БД). API-12 — read/guard, гарантований no-op, не write commit. Усі GET і API-26 (POST, але read-only DB) не повертають цей код. Збій читання/lock — 500 INTERNAL_ERROR; CLOCK_UNSAFE лише якщо час не можна безпечно перевірити. Відмова no-body/unknown query → 422 згідно §1, у т.ч. health/logout/list/detail без query. Transport codes застосовуються лише до фактичної транспортної помилки, не всі до кожного запиту.
- FR-20: API-18 закриває Published, API-07 виключає Closed, API-08 показує Closed із can_apply=false, API-09 забороняє create, API-13 забороняє Submit Draft, але дозволяє Withdraw у відповідних станах, API-23 дозволяє A05–09 на раніше поданих заявках, API-11/12 дозволяють Resume/Save Existing Draft без Submit. Повні сценарії CLOSED-01–08 у CSV. Жоден новий перехід не додано.
- FR-01/FR-04, AC-10.2, LR1-AC-04: API-02 відхиляє staff role 422; CLI bootstrap/provisioning тільки Administrator/Moderator; CLI не створює Student/Company. Для FR-04 CLI, не REST; негативний API-02 є доказом межі, а не реалізацією provisioning.
- Нормативне джерело — requirements §6, механізм — architecture §6. Попередній §10 описує перевірку етапу 7; актуальні результати етапу 8 — requirements §16 та [lab-01.md](lab-01.md). Усі execution tests NOT RUN.
