import os, re, sys
from pathlib import Path

os.environ.setdefault("CP_DB_USER", "cp")
os.environ.setdefault("CP_DB_PASSWORD", "cppass")
os.environ["CP_DB_NAME"] = os.environ.get("CP_TEST_DB", "celestia_test")   # NEVER the real DB
assert os.environ["CP_DB_NAME"].endswith("_test")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest
from app import create_app
import initdb


@pytest.fixture()
def app():
    app = create_app({"TESTING": False})
    initdb.build(app.config, with_demo=True)
    yield app


@pytest.fixture()
def client(app):
    return app.test_client()


def token(client, url="/login"):
    html = client.get(url).get_data(as_text=True)
    return re.search(r'name="csrf_token" value="([^"]+)"', html).group(1)


def post(client, url, data=None, page="/login", **kw):
    d = dict(data or {})
    d["csrf_token"] = token(client, page)
    return client.post(url, data=d, **kw)


def login(client, email="lumine@example.com", pw="Customer123", director=False):
    url = "/director/login" if director else "/login"
    return post(client, url, {"email": email, "password": pw}, page=url)


@pytest.fixture()
def cust(client):
    login(client)
    return client


@pytest.fixture()
def director(app):
    c = app.test_client()
    login(c, "director@celestiapassage.test", "Director123", director=True)
    return c


def sql(app, query, params=()):
    import mysql.connector
    c = app.config
    cn = mysql.connector.connect(host=c["DB_HOST"], user=c["DB_USER"], password=c["DB_PASSWORD"], database=c["DB_NAME"])
    cur = cn.cursor(prepared=True)
    cur.execute(query, params)
    rows = cur.fetchall() if cur.with_rows else []
    cn.commit(); cur.close(); cn.close()
    return rows


def slot_of(app, pkg, nth=0):
    return sql(app, "SELECT slot_id FROM package_slots WHERE package_id=%s AND is_open=1 ORDER BY departure_date LIMIT %s,1", (pkg, nth))[0][0]
