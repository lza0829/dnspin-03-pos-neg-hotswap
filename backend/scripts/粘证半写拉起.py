"""粘证半写拉起：拉起时先清残（半写证 + 负格残证），失败闭。

流程：制造半写（世清零但留证号 / 账旁残证）→ 拉起清理 → 再核一则。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import 连接, 库路径            # noqa: E402


def 主() -> int:
    if 库路径.exists():
        库路径.unlink()
    from app.modules import 析钉栈, 负粘滞守门

    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    键 = 负粘滞守门.正灌键
    # 制造半写：世代清零，证号留着；另塞一条账旁残证（世代 0）
    c.execute("UPDATE 负缓存格 SET 粘滞世代=0 WHERE 名键=? AND 态='活'", (键,))
    c.execute(
        "INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
        ("粘证-残-拉起", 键, 0, "账旁", None, 1.0),
    )
    c.commit()
    print("制造半写：负格证号残", c.execute(
        "SELECT COUNT(*) FROM 负缓存格 WHERE 粘滞证号 IS NOT NULL"
    ).fetchone()[0], "账旁残证", c.execute("SELECT COUNT(*) FROM 粘滞证").fetchone()[0])

    # 拉起：seed 的启动路径（初始化 + 半写清查）
    from app import seed
    seed.初始化库()

    残负 = c.execute(
        "SELECT COUNT(*) FROM 负缓存格 WHERE 粘滞证号 IS NOT NULL"
    ).fetchone()[0]
    残账 = c.execute("SELECT COUNT(*) FROM 粘滞证").fetchone()[0]
    c.close()
    assert 残负 == 0, f"负格残证未清: {残负}"
    assert 残账 == 0, f"账旁残证未清: {残账}"
    print("拉起清残通过：负格残 0 / 账旁残 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(主())
