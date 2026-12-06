import sqlite3

import pytest
from fastapi.testclient import TestClient
from httpx import ReadError
from test_applications import FIELDS, apply, internship, stored
from test_applications import application_app as application_app
from test_catalogue import moderator_headers

from app.clock import Clock
from app.data.uow import WriteTransaction, read_transaction

AUTH = "/api/v1/auth"
STUDENT = "/api/v1/students/me"
COMPANY = "/api/v1/companies/me/internships"
PROFILE = STUDENT + "/profile"
OWN_APPLICATIONS = STUDENT + "/applications"
PASSWORD = "Synthetic Application Password"


@pytest.fixture(params=["confirmed", "unknown", "response-loss"])
def fault(request, monkeypatch):
    failure = request.param

    def invoke(client, method, url, *, success, **kwargs):
        attempts = []
        original = WriteTransaction.commit

        def inject(transaction):
            attempts.append(True)
            if failure == "confirmed":
                assert transaction.connection.in_transaction
                raise sqlite3.OperationalError("synthetic confirmed fault")
            original(transaction)
            if failure == "unknown":
                raise sqlite3.OperationalError("synthetic unknown fault")

        async def lose_response(scope, receive, send):
            async def fail_on_headers(message):
                if message["type"] == "http.response.start":
                    assert message["status"] == success
                    raise ReadError("synthetic response loss")
                await send(message)

            await client.app(scope, receive, fail_on_headers)

        with monkeypatch.context() as patch:
            patch.setattr(WriteTransaction, "commit", inject)
            if failure == "response-loss":
                lost = TestClient(lose_response)
                try:
                    with pytest.raises(ReadError, match="synthetic response loss"):
                        lost.request(method, url, **kwargs)
                finally:
                    lost.close()
            else:
                response = client.request(method, url, **kwargs)
                code = "INTERNAL_ERROR" if failure == "confirmed" else "COMMIT_OUTCOME_UNKNOWN"
                assert response.status_code == 500 and response.json()["code"] == code
                assert set(response.json()) == {"code", "message"}
                assert "synthetic" not in response.text
        assert attempts == [True]
        return failure != "confirmed"

    return invoke


def _session_count(path):
    with read_transaction(path) as connection:
        return connection.execute("SELECT COUNT(*) FROM session").fetchone()[0]


def test_rec_sg_signup_recovers_with_explicit_login(application_app, fault):
    client, path, _, _, _ = application_app
    before = _session_count(path)
    credentials = {"email": "recovery-signup@example.org", "password": PASSWORD}
    signup = credentials | {"role": "Student"}
    committed = fault(client, "POST", AUTH + "/signup", success=201, json=signup)
    assert _session_count(path) == before + int(committed)
    login = client.post(AUTH + "/login", json=credentials)
    assert login.status_code == (200 if committed else 401)
    if committed:
        assert client.post(AUTH + "/signup", json=signup).status_code == 409
    with read_transaction(path) as connection:
        count = connection.execute(
            """SELECT COUNT(*) FROM user_account AS u
               JOIN student_profile AS p ON p.student_id = u.id WHERE u.email = ?""",
            (credentials["email"],),
        ).fetchone()[0]
        assert count == int(committed)


def test_rec_li_only_explicit_new_login_issues_a_token(application_app, fault):
    client, path, _, _, _ = application_app
    credentials = {"email": "student@example.org", "password": PASSWORD}
    before = _session_count(path)
    committed = fault(client, "POST", AUTH + "/login", success=200, json=credentials)
    assert _session_count(path) == before + int(committed)
    explicit = client.post(AUTH + "/login", json=credentials)
    assert explicit.status_code == 200 and _session_count(path) == before + int(committed) + 1
    headers = {"Authorization": f"Bearer {explicit.json()['token']}"}
    assert client.get(PROFILE, headers=headers).status_code == 200


def test_rec_lo_checks_revocation_without_reusing_token(application_app, fault):
    client, path, company, student, _ = application_app
    before = _session_count(path)
    other_login = client.post(AUTH + "/login", json={"email": "student@example.org", "password": PASSWORD})
    assert other_login.status_code == 200
    other = {"Authorization": f"Bearer {other_login.json()['token']}"}
    committed = fault(client, "POST", AUTH + "/logout", success=204, headers=student)
    assert client.get(PROFILE, headers=student).status_code == (401 if committed else 200)
    student.clear()
    assert _session_count(path) == before + 1
    assert client.get(PROFILE, headers=other).status_code == 200
    assert client.get(COMPANY, headers=company).status_code == 200


def test_rec_ca_recovers_from_own_application_list_and_history(application_app, fault):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    committed = fault(
        client, "POST", f"/api/v1/internships/{identifier}/applications", success=201,
        headers=student, json={"initial_status": "Submitted"},
    )
    recovered = client.get(OWN_APPLICATIONS, headers=student, params={"internship_id": identifier})
    assert recovered.status_code == 200 and len(recovered.json()) == int(committed)
    rows, history = stored(path)
    assert len(rows) == len(history) == int(committed)
    if committed:
        reference = recovered.json()[0]["application_reference"]
        details = client.get(f"{OWN_APPLICATIONS}/{reference}", headers=student)
        assert details.status_code == 200
        assert details.json()["submitted_at"] == rows[0]["submitted_at"]
        assert [event["new_status"] for event in details.json()["history"]] == ["Submitted"]
        assert apply(client, student, identifier, "Submitted").status_code == 409
        assert stored(path) == (rows, history)


@pytest.mark.parametrize("company_command", [False, True], ids=["student", "company"])
def test_rec_tr_reads_scoped_transition_result(application_app, fault, company_command):
    client, path, company, student, _ = application_app
    identifier = internship(client, path, company)
    created = apply(client, student, identifier, "Submitted")
    assert created.status_code == 201
    reference = created.json()["application_reference"]
    own = f"{OWN_APPLICATIONS}/{reference}"
    candidates = f"{COMPANY}/{identifier}/candidates"
    url = f"{candidates}/{reference}/status-commands" if company_command else f"{own}/status-commands"
    target = "Under Review" if company_command else "Withdrawn"
    before = stored(path)
    committed = fault(client, "POST", url, success=200, headers=company if company_command else student,
                      json={"expected_status": "Submitted", "target_status": target})
    expected = target if committed else "Submitted"
    recovered = client.get(own, headers=student)
    assert recovered.status_code == 200
    assert recovered.json()["application_status"] == expected
    assert [event["new_status"] for event in recovered.json()["history"]] == (
        ["Submitted", target] if committed else ["Submitted"]
    )
    response = client.get(candidates, headers=company)
    assert response.status_code == 200
    payload = response.json()
    projection, = payload["candidates"] + payload["withdrawn_history"]
    assert projection["application_reference"] == reference and projection["application_status"] == expected
    assert "history" not in projection
    assert len(stored(path)[1]) == len(before[1]) + int(committed)
    if not committed:
        assert stored(path) == before


def test_rec_ci_reads_own_list_then_details(application_app, fault):
    client, path, company, _, _ = application_app
    committed = fault(client, "POST", COMPANY, success=201, headers=company, json=FIELDS)
    response = client.get(COMPANY, headers=company)
    assert response.status_code == 200 and len(response.json()) == int(committed)
    with read_transaction(path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM internship_status_history").fetchone()[0] == int(committed)
    if committed:
        identifier = response.json()[0]["internship_id"]
        details = client.get(f"{COMPANY}/{identifier}", headers=company)
        assert details.status_code == 200 and details.json()["title"] == FIELDS["title"]


@pytest.mark.parametrize("moderated", [False, True], ids=["company", "moderator"])
def test_rec_it_reads_current_state_without_private_access(application_app, fault, moderated):
    client, path, company, student, wall = application_app
    identifier = internship(client, path, company, status="Draft" if moderated else "Published")
    own = f"{COMPANY}/{identifier}"
    if moderated:
        send = client.post(own + "/commands", headers=company,
                           json={"action": "send_for_review", "expected_status": "Draft"})
        assert send.status_code == 200
        moderator = moderator_headers(client, path, Clock(lambda: wall[0]))
        review = f"/api/v1/moderation/internships/{identifier}"
        initial = client.get(review, headers=moderator)
        assert initial.status_code == 200
        committed = fault(
            client, "POST", review + "/commands", success=200, headers=moderator,
            json={"action": "approve", "review_revision": initial.json()["review_revision"]},
        )
        assert client.get(review, headers=moderator).status_code == (404 if committed else 200)
        before, after = "Pending Review", "Published"
    else:
        committed = fault(client, "POST", own + "/commands", success=200, headers=company,
                          json={"action": "close", "expected_status": "Published"})
        before, after = "Published", "Closed"
    recovered = client.get(own, headers=company)
    assert recovered.status_code == 200 and recovered.json()["status"] == (after if committed else before)
    public = client.get(f"/api/v1/internships/{identifier}", headers=student)
    assert public.status_code == (404 if moderated and not committed else 200)
    with read_transaction(path) as connection:
        status = connection.execute(
            "SELECT new_status FROM internship_status_history WHERE internship_id = ? ORDER BY id DESC",
            (identifier,),
        ).fetchone()[0]
        if committed:
            assert status == after


@pytest.mark.parametrize("company_patch", [False, True], ids=["profile", "internship"])
def test_rec_pa_reads_owned_fields_and_no_history_mutation(application_app, fault, company_patch):
    client, path, company, student, _ = application_app
    if company_patch:
        identifier = internship(client, path, company, status="Draft")
        endpoint, headers, payload = f"{COMPANY}/{identifier}", company, {"title": "Recovery Title"}
    else:
        endpoint, headers = PROFILE, student
        payload = {"full_name": "Recovery Student", "academic_group": "SE-10"}
    before = client.get(endpoint, headers=headers).json()
    with read_transaction(path) as connection:
        history_before = connection.execute("SELECT * FROM internship_status_history").fetchall()
    committed = fault(client, "PATCH", endpoint, success=200, headers=headers, json=payload)
    response = client.get(endpoint, headers=headers)
    assert response.status_code == 200
    assert response.json() == (before | payload if committed else before)
    with read_transaction(path) as connection:
        assert connection.execute("SELECT * FROM internship_status_history").fetchall() == history_before
