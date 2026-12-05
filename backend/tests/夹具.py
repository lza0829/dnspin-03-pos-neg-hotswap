"""粘滞夹具两袋：sticky_hold_ok / sticky_hold_torn。"""
from app.db import 连接, 库路径
from app.modules import 析钉栈, 负粘滞守门

袋名_立稳 = "sticky_hold_ok"
袋名_撕裂 = "sticky_hold_torn"


def 重置():
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    return c


def 装袋(袋: str, 现在: float | None = None) -> dict:
    c = 重置()
    try:
        if 袋 == 袋名_立稳:
            # seed 已写死 svc.nx 负粘；证完整
            行 = 负粘滞守门.植入初始粘滞(c, 负粘滞守门.正灌键, 世代=7, 现在=现在)
            assert 行["粘滞世代"] == 7
            assert 负粘滞守门.守门(c, 负粘滞守门.正灌键, 现在)["放行"] is False
            return {"袋": 袋, "粘滞世代": 7, "证号": 行["证号"]}
        if 袋 == 袋名_撕裂:
            # 负格钉了世代，但证被撕，且正灌已试图抬同名键
            行 = 负粘滞守门.植入初始粘滞(c, 负粘滞守门.正灌键, 世代=7, 现在=现在)
            负粘滞守门.粘证撕(c, 行["证号"])
            正 = 负粘滞守门.正灌(c, 负粘滞守门.正灌键, 现在)
            assert 正["ok"] is False, "撕裂袋：无证正命中必须红"
            assert 正["胜方"] == "粘滞"
            return {"袋": 袋, "粘滞世代": 7, "证号": None, "被压": True}
        raise ValueError(f"未知粘滞夹具袋:{袋}")
    finally:
        c.close()


def 读袋(袋: str) -> dict:
    c = 连接()
    try:
        return 负粘滞守门.粘滞情(c, 负粘滞守门.正灌键)
    finally:
        c.close()
