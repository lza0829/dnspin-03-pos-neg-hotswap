"""API 测：路由分色（粘滞翻转红 / 正灌绿）、审计可点出被压正灌。"""
from fastapi.testclient import TestClient

from app.main import app


def _客():
    return TestClient(app)


def test_正灌绿在粘外():
    with _客() as 客:
        键 = "svc.nx.rel"  # 解粘键
        r = 客.post("/api/正灌", json={"名键": 键})
        assert r.status_code == 200
        assert r.json()["ok"] is True
        assert r.json()["正命中"] == "绿"


def test_正灌在粘内红():
    with _客() as 客:
        r = 客.post("/api/正灌", json={"名键": "svc.nx"})
        assert r.status_code == 200
        行 = r.json()
        assert 行["ok"] is False
        assert 行["错码"] == "负粘破"
        assert 行["粘阈号"].startswith("粘阈-")
        assert 行["胜方"] == "粘滞"


def test_粘滞翻转_胜方及审计():
    with _客() as 客:
        被压 = 客.post("/api/正灌", json={"名键": "svc.nx"}).json()
        assert 被压["ok"] is False
        r = 客.post("/api/粘滞翻转", json={"名键": "svc.nx"})
        assert r.status_code == 200
        assert r.json()["胜方"] == "粘滞"
        # 审计：拦截账可点出被压正灌
        拦 = 客.get("/api/列表/粘滞拦截账").json()
        assert 拦
        assert all(x["名键"] == "svc.nx" for x in 拦)
        assert any(x["粘阈号"].startswith("粘阈-") for x in 拦)
        情 = 客.get("/api/粘滞情").json()
        assert 情["粘滞态"] == "粘"
        assert 情["拦截数"] >= 1


def test_解粘后到期可抬():
    with _客() as 客:
        客.post("/api/解粘", json={"名键": "svc.nx"})
        r = 客.post("/api/正灌", json={"名键": "svc.nx"})
        assert r.json()["ok"] is True
        情 = 客.get("/api/粘滞情").json()
        assert 情["粘滞态"] == "解"
        assert 情["可正抬"] is True


def test_情概况带粘滞徽():
    with _客() as 客:
        情 = 客.get("/api/情概况").json()
        粘 = 情["粘滞"]
        assert 粘["名键"] == "svc.nx"
        assert 粘["粘滞态"] == "粘"
        assert 粘["粘阈号"].startswith("粘阈-svc.nx-")


def test_析核对带粘滞行():
    with _客() as 客:
        r = 客.get("/api/析核对").json()
        assert "粘滞行" in r
        行 = [x for x in r["粘滞行"] if x["名键"] == "svc.nx"][0]
        assert 行["粘滞证有无"] == "有"
        assert 行["粘滞世代"] == 7
        assert 行["合规"] is True
