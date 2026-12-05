"""粘内正命中红：粘滞世代未解时，正灌不得抬同名键为正命中。

样张须带粘阈号（粘阈-<名键>-<世代>）。
"""
from 夹具 import 袋名_立稳, 袋名_撕裂, 装袋, 读袋
from app.db import 连接
from app.modules import 负粘滞守门


def test_粘内正灌不放行_落拦截账带粘阈号():
    c = 连接()
    try:
        行 = 负粘滞守门.正灌(c, 负粘滞守门.正灌键)
        assert 行["ok"] is False
        assert 行["错码"] == 负粘滞守门.错码_负粘破
        assert 行["胜方"] == "粘滞"
        assert 行["行"] == []                       # 败方空手
        assert 行["粘滞世代"] == 7
        assert 行["粘阈号"].startswith(负粘滞守门.粘阈前缀)
        账 = c.execute(
            "SELECT 粘阈号,粘滞世代,证号 FROM 粘滞拦截账 WHERE 名键=?",
            (负粘滞守门.正灌键,),
        ).fetchone()
        assert 账 is not None
        assert 账["粘阈号"].startswith("粘阈-")
        assert 账["粘滞世代"] == 7
        assert 账["证号"]
    finally:
        c.close()


def test_粘内正格不得为正命中():
    c = 连接()
    try:
        行 = 负粘滞守门.正灌(c, 负粘滞守门.正灌键)
        assert 行["ok"] is False
        正 = c.execute(
            "SELECT COUNT(*) FROM 正缓存格 WHERE 名键=? AND 态='活'",
            (负粘滞守门.正灌键,),
        ).fetchone()[0]
        assert 正 == 0
        正命中 = c.execute(
            "SELECT COUNT(*) FROM 命中账 WHERE 名键=? AND 命中态='正命中'",
            (负粘滞守门.正灌键,),
        ).fetchone()[0]
        assert 正命中 == 0
    finally:
        c.close()


def test_粘证可翻到名键世代证号():
    c = 连接()
    try:
        证 = 负粘滞守门.粘滞证翻查(c, 负粘滞守门.正灌键)
        assert 证 is not None
        assert 证["名键"] == 负粘滞守门.正灌键
        assert 证["粘滞世代"] == 7
        assert 证["证号"]
        情 = 负粘滞守门.粘滞情(c, 负粘滞守门.正灌键)
        assert 情["粘滞态"] == "粘"
        assert 情["缺证"] is False
    finally:
        c.close()


def test_立稳袋样张带粘阈号():
    袋 = 装袋(袋名_立稳)
    情 = 读袋(袋名_立稳)
    assert 情["粘阈号"] == f"粘阈-svc.nx-{袋['粘滞世代']}"
    assert 情["证位置"] == "负格"


def test_撕裂袋正灌被压():
    袋 = 装袋(袋名_撕裂)
    assert 袋["被压"] is True


def test_失败闭_外事务出错不留半截():
    from app.modules import 析钉栈
    c = 连接()
    try:
        c.execute("BEGIN IMMEDIATE")
        c.execute("INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
                  ("粘证-半截", "svc.other", 3, "账旁", None, 1.0))
        # 故意再撞主键 → 失败闭：不提交，外层回滚后无残
        try:
            c.execute("INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
                      ("粘证-半截", "svc.other", 3, "账旁", None, 2.0))
        except Exception:
            c.rollback()
        assert c.execute("SELECT COUNT(*) FROM 粘滞证").fetchone()[0] == 0
    finally:
        c.close()
