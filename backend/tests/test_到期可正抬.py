"""到期可正抬：负粘格到期后，正灌放行、负旗灭、正命中可验。"""
from app.db import 连接
from app.modules import 负粘滞守门


def _过期(c, 名键):
    c.execute(
        "UPDATE 负缓存格 SET 入时=0, TTL秒=1 WHERE 名键=? AND 态='活'", (名键,)
    )
    c.commit()


def test_到期后解粘键正灌绿():
    c = 连接()
    try:
        键 = 负粘滞守门.解粘键
        # 解粘键初始无粘：直接正抬
        行 = 负粘滞守门.正灌(c, 键, 现在=10.0)
        assert 行["ok"] is True
        assert 行["正命中"] == "绿"
        情 = 负粘滞守门.粘滞情(c, 键, 现在=10.0)
        assert 情["可正抬"] is True
        assert 情["正活"] >= 1
    finally:
        c.close()


def test_到期可正抬_负旗灭():
    c = 连接()
    try:
        键 = 负粘滞守门.正灌键
        负粘滞守门.植入初始粘滞(c, 键, 世代=7)
        # 到期前守门不放行
        assert 负粘滞守门.守门(c, 键)["放行"] is False
        _过期(c, 键)
        # 到期后：粘滞态自动解除，正灌放行
        行 = 负粘滞守门.正灌(c, 键, 现在=999999.0)
        assert 行["ok"] is True
        assert 行["负旗灭"] >= 1
        负活 = c.execute(
            "SELECT COUNT(*) FROM 负缓存格 WHERE 名键=? AND 态='活'", (键,)
        ).fetchone()[0]
        assert 负活 == 0
        情 = 负粘滞守门.粘滞情(c, 键, 现在=999999.0)
        assert 情["粘滞态"] == "解"
        assert 情["粘滞世代"] == 0
    finally:
        c.close()


def test_到期抬写后负旗可点验():
    c = 连接()
    try:
        键 = 负粘滞守门.正灌键
        _过期(c, 键)
        行 = 负粘滞守门.正灌(c, 键, 现在=999999.0)
        assert 行["ok"] is True
        rows = c.execute(
            "SELECT 态,粘滞世代 FROM 负缓存格 WHERE 名键=?", (键,)
        ).fetchall()
        assert all(r["态"] == "废" for r in rows)
        assert all(r["粘滞世代"] == 0 for r in rows)
        存证 = c.execute(
            "SELECT COUNT(*) FROM 粘滞证 WHERE 名键=?", (键,)
        ).fetchone()[0]
        assert 存证 == 0
    finally:
        c.close()
