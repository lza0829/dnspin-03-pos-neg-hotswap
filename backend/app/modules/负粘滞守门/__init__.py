"""负粘滞守门：负缓存格粘滞世代未解时，正灌不得抬同名键为正命中。

主写归属：
  负缓存格   —— 粘滞世代 / 粘滞证号 的唯一主写方
  正缓存格   —— 旁听，仅在守门放行后落格
  命中账     —— 旁听，仅在守门放行后记账
  问询池     —— 旁听，仅在守门放行后改态
"""
from __future__ import annotations

import hashlib
import threading
import time
import uuid

正灌键 = "svc.nx"          # seed 写死的负粘键，正灌入口默认打它
解粘键 = "svc.nx.rel"      # 与正灌键拆开，专供到期可正抬用例
粘阈前缀 = "粘阈"
错码_负粘破 = "负粘破"


# --------------------------------------------------------------------------
# 内部工具
# --------------------------------------------------------------------------
def _now() -> float:
    return time.time()


def _摘要(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()[:16]


def _阈号(名键: str, 世代: int) -> str:
    return f"{粘阈前缀}-{名键}-{int(世代)}"


def _begin(c) -> bool:
    """独占事务；调用方已开事务时不重复开，也不替它提交。"""
    if c.in_transaction:
        return False
    c.execute("BEGIN IMMEDIATE")
    return True


def _活负格(c, 名键: str):
    return c.execute(
        "SELECT * FROM 负缓存格 WHERE 名键=? AND 态='活' ORDER BY 入时 DESC",
        (名键,),
    ).fetchall()


def _有效证(行: dict) -> bool:
    """一张证至少要有 名键 / 粘滞世代 / 证号 三件；缺任一即半写。"""
    return bool(行.get("证号")) and int(行.get("粘滞世代") or 0) > 0 and bool(行.get("名键"))


def _候选证(c, 名键: str) -> list[dict]:
    候选: list[dict] = []
    # 负缓存格侧钉世代
    for r in c.execute(
        "SELECT 格号,名键,粘滞世代,粘滞证号 FROM 负缓存格 WHERE 名键=?",
        (名键,),
    ).fetchall():
        if r["粘滞证号"]:
            候选.append(
                {
                    "证号": r["粘滞证号"],
                    "名键": r["名键"],
                    "粘滞世代": int(r["粘滞世代"] or 0),
                    "位置": "负格",
                    "格号": r["格号"],
                }
            )
    # 命中账旁听签发
    for r in c.execute(
        "SELECT 证号,名键,粘滞世代,位置,账号 FROM 粘滞证 WHERE 名键=?",
        (名键,),
    ).fetchall():
        候选.append(
            {
                "证号": r["证号"],
                "名键": r["名键"],
                "粘滞世代": int(r["粘滞世代"] or 0),
                "位置": r["位置"],
                "账号": r["账号"],
            }
        )
    return 候选


# --------------------------------------------------------------------------
# 粘滞证：只留一条；半写回空；混写当场红
# --------------------------------------------------------------------------
def 粘滞证翻查(c, 名键: str) -> dict | None:
    """翻到 名键 / 粘滞世代 / 证号。半写或空 → None；混写 → ValueError。"""
    有效 = [x for x in _候选证(c, 名键) if _有效证(x)]
    if len(有效) > 1:
        raise ValueError(f"粘滞证混写:{名键}")
    if not 有效:
        return None
    return 有效[0]


def 粘滞态(c, 名键: str, 现在: float | None = None) -> dict | None:
    """有活负格且世代未解、且未到期 → 粘滞态行；否则 None。"""
    now = 现在 if 现在 is not None else _now()
    for 格 in _活负格(c, 名键):
        世代 = int(格["粘滞世代"] or 0)
        if 世代 <= 0:
            continue
        if 格["入时"] + 格["TTL秒"] <= now:
            continue  # 已到期即自行解粘，不归守门扫
        return {
            "格号": 格["格号"],
            "名键": 名键,
            "粘滞世代": 世代,
            "粘阈号": _阈号(名键, 世代),
        }
    return None


def 守门(c, 名键: str = 正灌键, 现在: float | None = None) -> dict:
    """放行判定。粘滞未解 → 不放行，带 错码 / 粘阈号 / 证号；缺证回空。"""
    粘 = 粘滞态(c, 名键, 现在)
    if not 粘:
        return {"放行": True, "名键": 名键}
    证 = 粘滞证翻查(c, 名键)  # 混写直接抛红
    return {
        "放行": False,
        "名键": 名键,
        "错码": 错码_负粘破,
        "粘滞世代": 粘["粘滞世代"],
        "粘阈号": 粘["粘阈号"],
        "证号": (证 or {}).get("证号"),
        "缺证": 证 is None,
    }


# --------------------------------------------------------------------------
# 正灌：守门放行的正例；被压则败方回包装空手
# --------------------------------------------------------------------------
def 正灌(c, 名键: str = 正灌键, 现在: float | None = None, 问号: str | None = None) -> dict:
    now = 现在 if 现在 is not None else _now()
    own = _begin(c)
    try:
        粘 = 粘滞态(c, 名键, now)
        if 粘:
            证 = 粘滞证翻查(c, 名键)
            拦截号 = f"拦-{名键}-{threading.get_ident()}-{uuid.uuid4().hex[:8]}"
            c.execute(
                "INSERT INTO 粘滞拦截账(拦截号,名键,粘阈号,粘滞世代,证号,被压问号,时)"
                " VALUES(?,?,?,?,?,?,?)",
                (
                    拦截号,
                    名键,
                    粘["粘阈号"],
                    粘["粘滞世代"],
                    (证 or {}).get("证号"),
                    问号,
                    now,
                ),
            )
            if own:
                c.commit()
            return {
                "ok": False,
                "错码": 错码_负粘破,
                "名键": 名键,
                "粘滞世代": 粘["粘滞世代"],
                "粘阈号": 粘["粘阈号"],
                "证号": (证 or {}).get("证号"),
                "缺证": 证 is None,
                "胜方": "粘滞",
                "行": [],          # 败方空手
            }
        # 放行：负旗灭（到期或世代为 0 的活负格一并废止），再落正格
        负旗灭 = 0
        for 格 in _活负格(c, 名键):
            if int(格["粘滞世代"] or 0) > 0 and 格["入时"] + 格["TTL秒"] > now:
                # 理论上不会到这里（粘滞态已挡）；防御性失败闭
                raise ValueError("负粘破:粘滞世代未解")
            c.execute(
                "UPDATE 负缓存格 SET 态='废',粘滞世代=0,粘滞证号=NULL,粘滞位置='无' WHERE 格号=?",
                (格["格号"],),
            )
            c.execute("DELETE FROM 粘滞证 WHERE 名键=?", (名键,))
            负旗灭 += 1
        格号 = f"正-守-{int(now * 1000)}-{uuid.uuid4().hex[:6]}"
        c.execute(
            "INSERT INTO 正缓存格(格号,名键,应答摘要,TTL秒,入时,态) VALUES(?,?,?,?,?,?)",
            (格号, 名键, _摘要(f"{名键}:{now}"), 120, now, "活"),
        )
        账号 = f"账-守-{uuid.uuid4().hex[:10]}"
        c.execute(
            "INSERT INTO 命中账(账号,问号,名键,命中态,时) VALUES(?,?,?,?,?)",
            (账号, 问号 or f"灌-{int(now * 1000)}", 名键, "正命中", now),
        )
        if 问号:
            c.execute("UPDATE 问询池 SET 态='已答' WHERE 问号=?", (问号,))
        if own:
            c.commit()
        return {
            "ok": True,
            "名键": 名键,
            "格号": 格号,
            "账号": 账号,
            "负旗灭": 负旗灭,
            "正命中": "绿",
        }
    except Exception:
        if own:
            c.rollback()
        raise


# --------------------------------------------------------------------------
# 粘滞翻转：与正灌同窗对撞时只留粘滞胜方
# --------------------------------------------------------------------------
def 粘滞翻转(c, 名键: str = 正灌键, 现在: float | None = None) -> dict:
    now = 现在 if 现在 is not None else _now()
    own = _begin(c)
    try:
        活 = _活负格(c, 名键)
        if not 活:
            格号 = f"负-粘-{uuid.uuid4().hex[:10]}"
            c.execute(
                "INSERT INTO 负缓存格(格号,名键,拒因,TTL秒,入时,态,粘滞世代) VALUES(?,?,?,?,?,?,?)",
                (格号, 名键, "粘滞翻转", 60, now, "活", 1),
            )
            世代 = 1
        else:
            主 = 活[0]
            世代 = int(主["粘滞世代"] or 0) + 1
            c.execute(
                "UPDATE 负缓存格 SET 态='活',粘滞世代=? WHERE 格号=?",
                (世代, 主["格号"]),
            )
            # 邻键/旧格保持静默；仅主格钉世代
            格号 = 主["格号"]
        # 同窗已抬起的正格一律作废，粘滞胜方只留一条
        压落 = 0
        for 正 in c.execute(
            "SELECT 格号 FROM 正缓存格 WHERE 名键=? AND 态='活'", (名键,)
        ).fetchall():
            c.execute("UPDATE 正缓存格 SET 态='废' WHERE 格号=?", (正["格号"],))
            压落 += 1
        # 证：只钉负格侧，且一张
        证 = 粘滞证翻查(c, 名键)
        if 证 is None:
            证号 = f"粘证-{名键}-{世代}-{uuid.uuid4().hex[:8]}"
            c.execute(
                "UPDATE 负缓存格 SET 粘滞证号=?,粘滞位置='负格' WHERE 格号=?",
                (证号, 格号),
            )
        else:
            证号 = 证["证号"]
            if 证["位置"] == "负格":
                c.execute(
                    "UPDATE 负缓存格 SET 粘滞世代=?,粘滞证号=?,粘滞位置='负格' WHERE 格号=?",
                    (世代, 证号, 格号),
                )
            else:
                # 账旁证与负格钉世代不能混写：翻转为钉证时收掉账旁证
                c.execute("DELETE FROM 粘滞证 WHERE 证号=?", (证号,))
                c.execute(
                    "UPDATE 负缓存格 SET 粘滞证号=?,粘滞位置='负格' WHERE 格号=?",
                    (证号, 格号),
                )
        if own:
            c.commit()
        return {
            "ok": True,
            "胜方": "粘滞",
            "名键": 名键,
            "格号": 格号,
            "粘滞世代": 世代,
            "证号": 证号,
            "粘阈号": _阈号(名键, 世代),
            "压落正格": 压落,
        }
    except Exception:
        if own:
            c.rollback()
        raise


# --------------------------------------------------------------------------
# 解粘 / 到期解粘（到期本由 正灌 读取时自行解，此处供显式操作）
# --------------------------------------------------------------------------
def 解粘(c, 名键: str = 正灌键, 现在: float | None = None) -> dict:
    now = 现在 if 现在 is not None else _now()
    own = _begin(c)
    try:
        清 = 0
        for 格 in _活负格(c, 名键):
            c.execute(
                "UPDATE 负缓存格 SET 态='废',粘滞世代=0,粘滞证号=NULL,粘滞位置='无' WHERE 格号=?",
                (格["格号"],),
            )
            清 += 1
        c.execute("DELETE FROM 粘滞证 WHERE 名键=?", (名键,))
        if own:
            c.commit()
        return {"ok": True, "名键": 名键, "解粘格": 清, "时": now}
    except Exception:
        if own:
            c.rollback()
        raise


# --------------------------------------------------------------------------
# 粘证：负格侧钉世代 / 命中账旁听签发，二者只能留一条
# --------------------------------------------------------------------------
def 粘证签发(c, 名键: str = 正灌键, 位置: str = "负格", 账号: str | None = None) -> dict:
    if 位置 not in ("负格", "账旁"):
        raise ValueError(f"未知粘滞证位置:{位置}")
    own = _begin(c)
    try:
        证 = 粘滞证翻查(c, 名键)  # 混写直接抛红
        if 证 is not None:
            if 证["位置"] != 位置:
                raise ValueError(f"粘滞证混写:{名键}")
            if own:
                c.commit()
            return {"ok": True, "沿用": True, "名键": 名键, **证}
        粘 = 粘滞态(c, 名键)
        if not 粘:
            raise ValueError(f"无粘滞态可签:{名键}")
        世代 = 粘["粘滞世代"]
        证号 = f"粘证-{位置}-{名键}-{世代}-{uuid.uuid4().hex[:8]}"
        if 位置 == "负格":
            c.execute(
                "UPDATE 负缓存格 SET 粘滞证号=?,粘滞位置='负格' WHERE 格号=?",
                (证号, 粘["格号"]),
            )
        else:
            c.execute(
                "INSERT INTO 粘滞证(证号,名键,粘滞世代,位置,账号,时) VALUES(?,?,?,?,?,?)",
                (证号, 名键, 世代, "账旁", 账号, _now()),
            )
        if own:
            c.commit()
        return {
            "ok": True,
            "沿用": False,
            "证号": 证号,
            "名键": 名键,
            "粘滞世代": 世代,
            "位置": 位置,
        }
    except Exception:
        if own:
            c.rollback()
        raise


def 粘证撕(c, 证号: str) -> dict:
    """撕证不解放世代：粘内再灌仍红。"""
    own = _begin(c)
    try:
        撕格 = 0
        for r in c.execute(
            "SELECT 格号 FROM 负缓存格 WHERE 粘滞证号=?", (证号,)
        ).fetchall():
            c.execute(
                "UPDATE 负缓存格 SET 粘滞证号=NULL,粘滞位置='无' WHERE 格号=?", (r["格号"],)
            )
            撕格 += 1
        撕账旁 = c.execute("DELETE FROM 粘滞证 WHERE 证号=?", (证号,)).rowcount
        if own:
            c.commit()
        return {"ok": True, "证号": 证号, "撕格": 撕格, "撕账旁": 撕账旁}
    except Exception:
        if own:
            c.rollback()
        raise


# --------------------------------------------------------------------------
# 半写清查：拉起时清残，失败闭
# --------------------------------------------------------------------------
def 半写清查(c) -> dict:
    own = _begin(c)
    try:
        清账旁 = 0
        for r in c.execute("SELECT 证号,名键,粘滞世代,位置 FROM 粘滞证").fetchall():
            if not r["证号"] or not r["名键"] or int(r["粘滞世代"] or 0) <= 0 or r["位置"] not in ("负格", "账旁"):
                c.execute("DELETE FROM 粘滞证 WHERE 证号=?", (r["证号"],))
                清账旁 += 1
        清负格 = 0
        for r in c.execute(
            "SELECT 格号,粘滞证号,粘滞世代 FROM 负缓存格 WHERE 粘滞证号 IS NOT NULL"
        ).fetchall():
            if not r["粘滞证号"] or int(r["粘滞世代"] or 0) <= 0:
                c.execute(
                    "UPDATE 负缓存格 SET 粘滞证号=NULL,粘滞位置='无' WHERE 格号=?", (r["格号"],)
                )
                清负格 += 1
        if own:
            c.commit()
        return {"ok": True, "清账旁": 清账旁, "清负格": 清负格}
    except Exception:
        if own:
            c.rollback()
        raise


# --------------------------------------------------------------------------
# 情概况 / 析核对（旁听侧）
# --------------------------------------------------------------------------
def 粘滞情(c, 名键: str = 正灌键, 现在: float | None = None) -> dict:
    now = 现在 if 现在 is not None else _now()
    粘 = 粘滞态(c, 名键, now)
    证 = 粘滞证翻查(c, 名键)
    正活 = c.execute(
        "SELECT COUNT(*) FROM 正缓存格 WHERE 名键=? AND 态='活'", (名键,)
    ).fetchone()[0]
    负活 = c.execute(
        "SELECT COUNT(*) FROM 负缓存格 WHERE 名键=? AND 态='活'", (名键,)
    ).fetchone()[0]
    拦 = c.execute(
        "SELECT COUNT(*) FROM 粘滞拦截账 WHERE 名键=?", (名键,)
    ).fetchone()[0]
    return {
        "名键": 名键,
        "粘滞态": "粘" if 粘 else "解",
        "粘滞世代": 粘["粘滞世代"] if 粘 else 0,
        "粘阈号": 粘["粘阈号"] if 粘 else "",
        "证号": (证 or {}).get("证号") or "",
        "证位置": (证 or {}).get("位置") or "无",
        "缺证": 粘 is not None and (证 is None),
        "负活": 负活,
        "正活": 正活,
        "拦截数": 拦,
        "可正抬": 粘 is None,
    }


def 析核对粘滞(c, 现在: float | None = None) -> list[dict]:
    """按名键交 名键 / 粘滞证有无 / 正负态 / 粘滞世代。"""
    now = 现在 if 现在 is not None else _now()
    名键集 = {
        r[0]
        for r in c.execute(
            "SELECT 名键 FROM 负缓存格 UNION SELECT 名键 FROM 正缓存格"
        ).fetchall()
    }
    行 = []
    for 名键 in sorted(名键集):
        粘 = 粘滞态(c, 名键, now)
        try:
            证 = 粘滞证翻查(c, 名键)
            混写 = False
        except ValueError:
            证 = None
            混写 = True
        正活 = c.execute(
            "SELECT COUNT(*) FROM 正缓存格 WHERE 名键=? AND 态='活'", (名键,)
        ).fetchone()[0]
        负活 = c.execute(
            "SELECT COUNT(*) FROM 负缓存格 WHERE 名键=? AND 态='活'", (名键,)
        ).fetchone()[0]
        合规 = not 混写
        if 粘:
            if 证 is None:
                合规 = False  # 无证却压着
            if 正活:
                合规 = False  # 粘内正命中红
        行.append(
            {
                "名键": 名键,
                "粘滞世代": 粘["粘滞世代"] if 粘 else 0,
                "粘滞证有无": "有" if 证 else "无",
                "证号": (证 or {}).get("证号"),
                "粘阈号": 粘["粘阈号"] if 粘 else "",
                "正负态": "正" if 正活 else ("负" if 负活 else "空"),
                "正活": 正活,
                "负活": 负活,
                "混写": 混写,
                "合规": 合规,
            }
        )
    return 行


# --------------------------------------------------------------------------
# seed 植入：svc.nx 已负粘；正灌键与解粘键拆开（解粘键不植粘）
# --------------------------------------------------------------------------
def 植入初始粘滞(c, 名键: str = 正灌键, 世代: int = 7, 现在: float | None = None) -> dict:
    now = 现在 if 现在 is not None else _now()
    own = _begin(c)
    try:
        格号 = f"负-init-{名键}"
        证号 = f"粘证-{名键}-{世代}-init"
        c.execute("DELETE FROM 负缓存格 WHERE 格号=?", (格号,))
        c.execute(
            "INSERT INTO 负缓存格(格号,名键,拒因,TTL秒,入时,态,粘滞世代,粘滞证号,粘滞位置)"
            " VALUES(?,?,?,?,?,?,?,?,?)",
            (格号, 名键, "权威无答", 3600, now, "活", 世代, 证号, "负格"),
        )
        # 解粘键显式不植粘：与正灌键拆开
        if own:
            c.commit()
        return {"ok": True, "名键": 名键, "粘滞世代": 世代, "证号": 证号, "粘阈号": _阈号(名键, 世代)}
    except Exception:
        if own:
            c.rollback()
        raise
