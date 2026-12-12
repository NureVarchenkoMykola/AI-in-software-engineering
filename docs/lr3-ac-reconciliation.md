# LR3 acceptance coverage reconciliation

LR3-INT-10-R4 reviewed the 22 original PARTIAL surfaces in the [gap matrix](../reports/lr3/test-gap-matrix.csv). The coordinator accepted the Batch B test functions. These recommendations concern the implemented API scope. UI scenarios remain separate. The traceability CSV remains the normative record.

E = SUFFICIENT EXISTING EVIDENCE; I = SUFFICIENT AFTER INTEGRATION; N = PENDING NORMATIVE DECISION; T = ADDITIONAL TEST REQUIRED.

| Surface | Original gap | Evidence | R4 disposition |
| --- | --- | --- | --- |
| TR-0003 AC-10.3 | auth login for all roles | P01 + Student login, expiry/role | E |
| TR-0005 AC-10.5 | revoked token GET | Profile role isolation + logout session test | E |
| TR-0010 AC-01.5 | ownership and privacy | Profile role isolation, invalid6, candidate visibility | E |
| TR-0018 AC-03.2 | isolated exact direction | AI-03 + catalogue AND/reset | E |
| TR-0025 AC-04.3 | Create precedence | P02 + deadline/state and reapply oracles | E |
| TR-0038 AC-06.4 | terminal DELETE absence | P03 + terminal Withdraw guard | E |
| TR-0042 AC-06.8 | persisted history/API split | test_details_project_connected_persisted_history_without_writes | E |
| TR-0047 AC-07.4 | same ID in catalogue after Approve | P04 | E |
| TR-0048 AC-07.5 | same ID absent after Reject | P04 | E |
| TR-0050 AC-07.7 | strict values and incomplete Send | P05 + HUM-03 + calendar/Send HUM-05 | E |
| TR-0052 AC-07.9 | Closed workflow | close preservation, Submit order, Resume/Save, Withdraw and candidate commands | E |
| TR-0053 AC-07.10 | actions by state | HUM-01 + company ownership | E |
| TR-0056 AC-07.13 | optional/500/501 and owner projection | reject boundary, invalid commands and state projection | E |
| TR-0057 AC-07.14 | actor wording | role matrix + real Approve/Reject | E |
| TR-0063 AC-08.6 | only Draft empty result | P06 + zero/Withdrawn/mixed inherited cases | E |
| TR-0144 LR1-AC-05 | phone, optional email | profile boundary/atomic invalid/clear tests; P07 maps to DT-07 separately | E |
| TR-0147 LR1-AC-08 | isolated persisted spelling/order difference | inherited revert/no-op, substantive places correction; P11 isolated case/order PASS | E |
| TR-0148 LR1-AC-09 | strict and nullable Places / empty Stack | P05 + invalid create/PATCH and omission/null cases | E |
| TR-0149 LR1-AC-10 | live projection beyond Places | P08 | E |
| TR-0153 LR1-AC-14 | staged PATCH and identical foreign/missing errors | P09 + ERR-P03 + AI-01 | E |
| TR-0166 AC-07.9 | repeat Close and Send from Closed | close preservation, repeat 409, Send STATE_CONFLICT and unchanged snapshot | E |
| TR-0370 AC-04.1 + AC-07.7 | location correction on same ID | HUM-03 | E |

TR-0269 has sufficient evidence: the inherited stale Reject case, HUM-02 stale Approve with snapshot and P10 safe envelope. AI-02 independently checks U+0027 round-trip. The published G5 evidence is pinned to 2e8d38c69455145dbaf601292fbe316cc3e880f1.

## Normative clarifications agreed by the team

- TR-0042: SQLite history stores previous/new status, time and role. API-11 HistoryEvent exposes exactly new_status, changed_at and initiator_role. The existing combined SQLite/API test verifies both surfaces. The team agreed to the persisted/API split on 12 December 2026, as reported by the coordinator.
- TR-0057: Moderator calls API-15/API-17 and receives 403. Valid Moderator Approve/Reject through API-21 returns 200. The team agreed to this action-cell clarification on 12 December 2026, as reported by the coordinator. The runtime evidence for both outcomes already exists.

## P11 execution

D-77 / LR1-AC-08 / TR-0147: a case-only change and an order-only change to technology_stack each persist the exact edited array. The PATCH preserves all other persisted fields except updated_at and appends no history. Send succeeds with revision 2 and adds exactly one Rejected to Pending Review event. Both targeted paths passed in 3.19 s, one warning, exit 0. [Run evidence](../reports/lr3/ac-completion/p11/run-metadata.json).

## LR3-FAST-01 — T1 candidate verification

Tested merge commit: 3604d81dc7f8592c5eed0980060f048c119c9f20. App tree: 593c7eb31d8de32b0cc14677112a3d8814f166cb. Tests tree: 468be5ca1035c9b2e80e5bcedcf259b35ffc42fd. Python 3.14.5, SQLite 3.50.4, all 39 lock versions matched, pip check PASS.

| Metric | T0 | T1 candidate |
| --- | --- | --- |
| Collected cases | 328 | 354, exact union of inherited IDs plus P11 |
| Standard pytest | 328 passed, 1 warning in 341.03s | 354 passed, 1 warning in 191.78s (0:03:11) |
| Standard wall time | 357.04s | 198.82s |
| Line coverage | 1941/2042 = 95.05% | 1941/2042 = 95.05% |
| Branch coverage | 392/482 = 81.33% | 392/482 = 81.33% |

The coverage run exited 0 in 174.34s wall time. All execution exit codes, exact commands and logs are in the [run evidence](../reports/lr3/t1-candidate/run-metadata.json); the [raw coverage JSON](../reports/lr3/coverage-t1-candidate.json) is bound to the execution metadata by SHA-256. Ruff E4,E7,E9,F,I passed. Runtime comparisons use the standard uninstrumented pytest runs; the observed times include host load. All five HUM contributions and P01–P11 are present. The isolated TR-0147 oracle and the HUM-05 calendar evidence are now available in the candidate.

Updated technical disposition: 22/22 original PARTIAL surfaces have sufficient technical evidence within the implemented API scope. TR-0042 and TR-0057 are AGREED by the team as reported by coordinator David Tavdgiridze. UI coverage is separate. The coordinator confirmed acceptance of all five personal contributions and all five cross-explanations. G5 CLOSED — ACCEPTED. G6 CLOSED — ACCEPTED under LR3-FAST-04. The 22 API/INTEGRATION rows record PASS in traceability.csv. The annotated tag lab03-t1-frozen identifies the frozen commit. Mutation score NOT MEASURED.
