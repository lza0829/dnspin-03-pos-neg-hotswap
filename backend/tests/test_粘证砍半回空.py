"""粘证砍半回空：证只剩一半（缺世代/缺证号/缺名键）→ 翻查回空、守门判缺证。"""
from app.db import 连接
from app.modules import 析钉栈, 负粘滞守门


def _清():
    from app.db import 库路径
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    return c


def test_证号被清_翻查回空():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        c.execute(
            "UPDATE 负缓存格 SET 粘滞证号=NULL WHERE 名键=? AND 态='活'", (键,)
        )
        c.commit()
        assert 负粘滞守门.粘滞证翻查(c, 键) is None
        守 = 负粘滞守门.守门(c, 键)
        assert 守["放行"] is False
        assert 守["缺证"] is True
        assert 守["证号"] is None
    finally:
        c.close()


def test_世代砍半_翻查回空():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        c.execute(
            "UPDATE 负缓存格 SET 粘滞世代=0 WHERE 名键=? AND 态='活'", (键,)
        )
        c.commit()
        assert 负粘滞守门.粘滞证翻查(c, 键) is None
        # 世代清零即非粘滞态，守门自然放行
        assert 负粘滞守门.粘滞态(c, 键) is None
        assert 负粘滞守门.守门(c, 键)["放行"] is True
    finally:
        c.close()


def test_半写清查清残():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        c.execute(
            "UPDATE 负缓存格 SET 粘滞世代=0 WHERE 名键=? AND 态='活'", (键,)
        )
        c.execute(
            "INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
            ("粘证-残-1", 键, 0, "账旁", None, 1.0),
        )
        c.commit()
        行 = 负粘滞守门.半写清查(c)
        assert 行["清账旁"] >= 1
        assert 行["清负格"] >= 1
        存 = c.execute("SELECT COUNT(*) FROM 粘滞证").fetchone()[0]
        assert 存 == 0
    finally:
        c.close()


def test_证号与世代均全_才返回():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        证 = 负粘滞守门.粘滞证翻查(c, 键)
        assert 证 is not None
        assert 证["粘滞世代"] == 7
    finally:
        c.close()
