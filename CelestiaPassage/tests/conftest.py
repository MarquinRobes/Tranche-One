import sys
from datetime import date, timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from celestia import create_app  # noqa: E402

DIRECTOR = ("director@celestiapassage.com", "director123")
TRAVELER = ("traveler@celestiapassage.com", "traveler123")


class Api:
    """Thin test client that behaves like the browser: keeps cookies and the CSRF token."""

    def __init__(self, app):
        self.client = app.test_client()
        self.csrf = ""
        self.refresh()

    def refresh(self):
        data = self.client.get("/api/bootstrap").get_json()
        self.csrf = data["csrfToken"]
        return data

    def call(self, method, path, body=None, csrf=True, **kwargs):
        headers = {"X-CSRF-Token": self.csrf} if csrf else {}
        if body is not None:
            kwargs["json"] = body
        return self.client.open(path, method=method, headers=headers, **kwargs)

    def get(self, path, **kw):
        return self.call("GET", path, **kw)

    def post(self, path, body=None, **kw):
        return self.call("POST", path, body, **kw)

    def patch(self, path, body=None, **kw):
        return self.call("PATCH", path, body, **kw)

    def put(self, path, body=None, **kw):
        return self.call("PUT", path, body, **kw)

    def delete(self, path, **kw):
        return self.call("DELETE", path, **kw)

    def login(self, creds):
        response = self.post("/api/auth/login", {"email": creds[0], "password": creds[1]})
        assert response.status_code == 200, response.get_json()
        self.csrf = response.get_json()["csrfToken"]
        return response


@pytest.fixture()
def app(tmp_path):
    return create_app({"TESTING": True, "SECRET_KEY": "test-secret", "DATABASE": str(tmp_path / "test.db"),
                       "PASSWORD_HASH_METHOD": "pbkdf2:sha256:1000"})


@pytest.fixture()
def anon(app):
    return Api(app)


@pytest.fixture()
def traveler(app):
    api = Api(app)
    api.login(TRAVELER)
    return api


@pytest.fixture()
def director(app):
    api = Api(app)
    api.login(DIRECTOR)
    return api


def future(days=10):
    return (date.today() + timedelta(days=days)).isoformat()


def booking_payload(package="mondstadt", travelers=2, days=10, **overrides):
    payload = {
        "package": package,
        "date": future(days),
        "travelers": travelers,
        "name": "Aether Traveler",
        "email": "traveler@celestiapassage.com",
        "passengers": [
            {"fullName": f"Traveler Number{'' if i == 0 else ' ' + 'Ab'[i % 2]}", "age": 20 + i,
             "passportNo": f"TVT-10000{i}", "dietary": ""}
            for i in range(travelers)
        ],
    }
    payload.update(overrides)
    return payload


def slots_of(api, key):
    return api.get("/api/bootstrap").get_json()["packages"][key]["slots"]
