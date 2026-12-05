"""粘滞翻转与正灌同窗对撞：真双线程（threading.Barrier 起跑，禁 sleep 假并发）。

只留粘滞胜方：同窗内两线程各自开独立连接，线程甲翻粘、线程乙正灌；
粘滞世代未解，正灌必被压，正格与正命中不得出现。
"""
from __future__ import annotations

import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import 连接, 库路径          # noqa: E402
from app.modules import 析钉栈, 负粘滞守门  # noqa: E402

名键 = 负粘滞守门.正灌键
闸门 = threading.Barrier(2)
结果: dict[str, dict] = {}
错误: list[str] = []
锁 = threading.Lock()


def _记(名: str, 行: dict) -> None:
    with 锁:
        结果[名] = 行


def 翻粘线程() -> None:
    c = 连接()
    try:
        闸门.wait(timeout=10)
        行 = 负粘滞守门.粘滞翻转(c, 名键)
        _记("翻粘", 行)
    except Exception as e:  # noqa: BLE001
        错误.append(f"翻粘:{e}")
    finally:
        c.close()


def 正灌线程() -> None:
    c = 连接()
    try:
        闸门.wait(timeout=10)
        行 = 负粘滞守门.正灌(c, 名键)
        _记("正灌", 行)
    except Exception as e:  # noqa: BLE001
        错误.append(f"正灌:{e}")
    finally:
        c.close()


def 主() -> int:
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    c.close()

    甲 = threading.Thread(target=翻粘线程, name="翻粘")
    乙 = threading.Thread(target=正灌线程, name="正灌")
    甲.start()
    乙.start()
    甲.join()
    乙.join()
    if 错误:
        print("线程错误:", 错误)
        return 2

    翻 = 结果["翻粘"]
    灌 = 结果["正灌"]
    assert 翻["ok"] and 翻["胜方"] == "粘滞", 翻
    assert 灌["ok"] is False, "同窗正灌必须被粘滞压住"
    assert 灌["胜方"] == "粘滞", 灌
    assert 灌["行"] == [], "败方须空手"

    c = 连接()
    try:
        正活 = c.execute(
            "SELECT COUNT(*) FROM 正缓存格 WHERE 名键=? AND 态='活'", (名键,)
        ).fetchone()[0]
        正命中 = c.execute(
            "SELECT COUNT(*) FROM 命中账 WHERE 名键=? AND 命中态='正命中'", (名键,)
        ).fetchone()[0]
        情 = 负粘滞守门.粘滞情(c, 名键)
    finally:
        c.close()
    assert 正活 == 0, "同窗后不得留活正格"
    assert 正命中 == 0, "同窗后不得留正命中"
    assert 情["粘滞态"] == "粘"
    assert 情["拦截数"] >= 1
    print("对撞通过：粘滞胜方，粘阈号", 情["粘阈号"], "拦截", 情["拦截数"])
    return 0


if __name__ == "__main__":
    raise SystemExit(主())
