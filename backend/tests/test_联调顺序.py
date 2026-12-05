"""联调顺序：粘内红 → 到期可抬 → 砍半回空 → 撕证再灌红。

每段使用独立库重置；顺序本身保证前一段的产物不会污染后一段。
"""
from app.db import 连接, 库路径
from app.modules import 析钉栈, 负粘滞守门

键 = 负粘滞守门.正灌键


def _重置():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    return c


def test_联调四段():
    # 段一：粘内红
    c = _重置()
    try:
        r = 负粘滞守门.正灌(c, 键)
        assert r["ok"] is False and r["胜方"] == "粘滞"
    finally:
        c.close()

    # 段二：到期可抬
    c = _重置()
    try:
        c.execute("UPDATE 负缓存格 SET 入时=0, TTL秒=1 WHERE 名键=? AND 态='活'", (键,))
        c.commit()
        r = 负粘滞守门.正灌(c, 键, 现在=999999.0)
        assert r["ok"] is True and r["负旗灭"] >= 1
    finally:
        c.close()

    # 段三：砍半回空
    c = _重置()
    try:
        c.execute("UPDATE 负缓存格 SET 粘滞证号=NULL WHERE 名键=? AND 态='活'", (键,))
        c.commit()
        assert 负粘滞守门.粘滞证翻查(c, 键) is None
        assert 负粘滞守门.守门(c, 键)["缺证"] is True
    finally:
        c.close()

    # 段四：撕证再灌红
    c = _重置()
    try:
        证 = 负粘滞守门.粘滞证翻查(c, 键)
        负粘滞守门.粘证撕(c, 证["证号"])
        r = 负粘滞守门.正灌(c, 键)
        assert r["ok"] is False and r["缺证"] is True
    finally:
        c.close()
