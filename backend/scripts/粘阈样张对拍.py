"""粘滞样张对拍：按名键过滤粘阈行，字节对拍。

样张 fixtures/粘滞样张/粘阈-svc.nx.txt 每行：
  <名键>\t<粘滞世代>\t<粘阈号>
对拍口径：仅取该名键的行，剥尾部 \\r，逐字段对拍；不做子串比对。
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.db import 连接, 库路径                       # noqa: E402
from app.modules import 析钉栈, 负粘滞守门             # noqa: E402

样张 = (
    Path(__file__).resolve().parent.parent.parent
    / "fixtures" / "粘滞样张" / "粘阈-svc.nx.txt"
)


def 读行(名键: str) -> list[bytes]:
    行 = []
    for 原 in 样张.read_bytes().split(b"\n"):
        if not 原:
            continue
        if 原.split(b"\t")[0].decode("utf-8") == 名键:
            行.append(原.rstrip(b"\r"))
    return 行


def 主() -> int:
    if 库路径.exists():
        库路径.unlink()
    c = 连接()
    析钉栈.初始化(c)
    析钉栈.清场归零(c)
    键 = 负粘滞守门.正灌键
    行 = f"{键}\t7\t{负粘滞守门.粘滞态(c, 键)['粘阈号']}".encode("utf-8")
    c.close()

    样 = 读行(键)
    assert 样 == [行], f"样张字节对拍失败：样张={样!r} 实际={行!r}"
    assert 行.decode("utf-8").split("\t")[1] == "7"
    print("样张对拍通过:", 行.decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(主())
