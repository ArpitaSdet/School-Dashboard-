import os
import sys
from pathlib import Path
from fastapi.testclient import TestClient

# Use isolated test SQLite DB for automated unit/integration tests
TEST_DB = Path(__file__).resolve().parent / "test_arkashine.db"
if TEST_DB.exists():
    TEST_DB.unlink()

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB.as_posix()}"
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402


def test_seeded_test_users_and_role_logins():
    with TestClient(app) as client:
        res = client.get("/api/auth/test-users")
        assert res.status_code == 200
        users = res.json()
        assert len(users) == 5
        user_ids_by_role = {u["role"]: u["userId"] for u in users}
        assert user_ids_by_role == {
            "arkashine": "ARK-001",
            "partner": "PTR-001",
            "principal": "PRN-001",
            "faculty": "FAC-001",
            "student": "STU-001",
        }

        credentials = [
            ("ARK-001", "admin123", "arkashine"),
            ("PTR-001", "partner123", "partner"),
            ("PRN-001", "principal123", "principal"),
            ("FAC-001", "faculty123", "faculty"),
            ("STU-001", "student123", "student"),
        ]
        for uid, pwd, expected_role in credentials:
            login_res = client.post(
                "/api/auth/login",
                json={"identifier": uid, "password": pwd, "role": expected_role},
            )
            assert login_res.status_code == 200, login_res.text
            body = login_res.json()
            assert body["user"]["userId"] == uid
            assert body["user"]["role"] == expected_role
            assert body["access_token"]

            me_res = client.get(
                "/api/auth/me",
                headers={"Authorization": f"Bearer {body['access_token']}"},
            )
            assert me_res.status_code == 200
            assert me_res.json()["userId"] == uid


def test_invalid_login_and_role_mismatch():
    with TestClient(app) as client:
        bad_pwd = client.post(
            "/api/auth/login",
            json={"identifier": "ARK-001", "password": "wrong", "role": "arkashine"},
        )
        assert bad_pwd.status_code == 401

        mismatch = client.post(
            "/api/auth/login",
            json={"identifier": "STU-001", "password": "student123", "role": "arkashine"},
        )
        assert mismatch.status_code == 403


def test_bootstrap_and_school_creation_persistence():
    with TestClient(app) as client:
        boot = client.get("/api/bootstrap")
        assert boot.status_code == 200
        data = boot.json()
        assert len(data["schools"]) >= 4
        assert len(data["students"]) >= 54

        login_res = client.post(
            "/api/auth/login",
            json={"identifier": "ARK-001", "password": "admin123", "role": "arkashine"},
        )
        token = login_res.json()["access_token"]

        create_res = client.post(
            "/api/schools",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "id": "SCH-99",
                "code": "TST-99",
                "name": "Test Postgres School",
                "partnerId": "PARTNER-01",
                "principalName": "Dr. Test Principal",
                "principalEmail": "test@school.edu",
                "principalPhone": "+91 99999 00000",
                "facultyName": "Prof. Test",
                "facultyPhone": "+91 88888 00000",
                "city": "Pune",
                "state": "Maharashtra",
                "pinCode": "411001",
                "status": "Running",
            },
        )
        assert create_res.status_code == 200
        assert create_res.json()["id"] == "SCH-99"

        schools_res = client.get("/api/schools")
        assert any(s["id"] == "SCH-99" for s in schools_res.json())
