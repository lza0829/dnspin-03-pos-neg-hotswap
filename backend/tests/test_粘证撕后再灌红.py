"""粘证撕后再灌红：撕证不放世代，粘内再灌仍被压红；混写当场红。"""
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


def test_撕证再灌仍红():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        证 = 负粘滞守门.粘滞证翻查(c, 键)
        负粘滞守门.粘证撕(c, 证["证号"])
        assert 负粘滞守门.粘滞证翻查(c, 键) is None
        行 = 负粘滞守门.正灌(c, 键)
        assert 行["ok"] is False
        assert 行["胜方"] == "粘滞"
        assert 行["缺证"] is True
    finally:
        c.close()


def test_混写当场红():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        负粘滞守门.粘证撕(c, "无此证")  # 撕不存在：不影响
        负粘滞守门.粘证签发(c, 键, "负格")
        # 再在账旁签一张 → 两条有效证 → 混写
        c.execute(
            "INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
            ("粘证-混-1", 键, 7, "账旁", "账-x", 1.0),
        )
        c.commit()
        try:
            负粘滞守门.粘滞证翻查(c, 键)
        except ValueError as e:
            assert "混写" in str(e)
        else:
            raise AssertionError("混写未红")
    finally:
        c.close()


def test_证只一条_盯住主写():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        负粘滞守门.粘证签发(c, 键, "负格")
        证 = 负粘滞守门.粘滞证翻查(c, 键)
        assert 证["位置"] == "负格"
    finally:
        c.close()


def test_邻键粘滞票禁串():
    c = _清()
    try:
        邻 = "svc.local"
        # 给邻键单独翻粘
        负粘滞守门.粘滞翻转(c, 邻)
        证本 = 负粘滞守门.粘滞证翻查(c, 负粘滞守门.正灌键)
        证邻 = 负粘滞守门.粘滞证翻查(c, 邻)
        assert 证本["名键"] == 负粘滞守门.正灌键
        assert 证邻["名键"] == 邻
        assert 证本["证号"] != 证邻["证号"]
    finally:
        c.close()


def test_无证粘滞_析核对红():
    c = _清()
    try:
        键 = 负粘滞守门.正灌键
        证 = 负粘滞守门.粘滞证翻查(c, 键)
        负粘滞守门.粘证撕(c, 证["证号"])
        行 = [x for x in 负粘滞守门.析核对粘滞(c) if x["名键"] == 键][0]
        assert 行["粘滞证有无"] == "无"
        assert 行["粘滞世代"] == 7
        assert 行["正负态"] == "负"
        assert 行["合规"] is False
    finally:
        c.close()
