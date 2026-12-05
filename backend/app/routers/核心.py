from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.db import 连接
from app.modules import 析钉栈
from app.modules import 负粘滞守门

api = APIRouter()


class 窗体(BaseModel):
    条数: int = Field(default=3, ge=1, le=8)
    名键: str = "svc.local"
    现在: float | None = None


class 粘滞窗体(BaseModel):
    名键: str = 负粘滞守门.正灌键
    现在: float | None = None
    问号: str | None = None


def _run(fn, *a, **kw):
    c = 连接()
    try:
        return fn(c, *a, **kw)
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    finally:
        c.close()


@api.get("/api/健康")
def 健康():
    return {"ok": True, "名": "析钉"}


@api.get("/api/情概况")
def 情概况():
    return _run(析钉栈.情概况)


@api.get("/api/列表/{name}")
def 列表(name: str):
    return _run(析钉栈.列表, name)


@api.post("/api/清场归零")
def 清场归零():
    return _run(析钉栈.清场归零)


@api.post("/api/灌一撮问询")
def 灌一撮问询(body: 窗体):
    return _run(析钉栈.灌一撮问询, body.条数)


@api.post("/api/扫废到期")
def 扫废到期(body: 窗体):
    return _run(析钉栈.扫废到期, body.现在)


@api.post("/api/权威刷新回填")
def 权威刷新回填(body: 窗体):
    return _run(析钉栈.权威刷新回填, body.名键)


@api.post("/api/半截回填")
def 半截回填(body: 窗体):
    return _run(析钉栈.半截回填, body.名键)


@api.get("/api/析核对")
def 析核对():
    return _run(析钉栈.析核对)


# ---------------- 负粘滞守门（核心路由挂载） ----------------
@api.post("/api/粘滞翻转")
def 粘滞翻转(body: 粘滞窗体 = 粘滞窗体()):
    """粘滞入口（红）：翻起/续钉负粘滞世代。"""
    return _run(负粘滞守门.粘滞翻转, body.名键, body.现在)


@api.post("/api/正灌")
def 正灌(body: 粘滞窗体 = 粘滞窗体()):
    """正灌入口（绿）：守门放行才抬正命中；粘滞未解则被压空手。"""
    return _run(负粘滞守门.正灌, body.名键, body.现在, body.问号)


@api.post("/api/解粘")
def 解粘(body: 粘滞窗体 = 粘滞窗体()):
    return _run(负粘滞守门.解粘, body.名键, body.现在)


@api.post("/api/粘证签发")
def 粘证签发(body: 粘滞窗体 = 粘滞窗体()):
    return _run(负粘滞守门.粘证签发, body.名键, "负格")


@api.post("/api/粘证撕")
def 粘证撕(证号: str):
    return _run(负粘滞守门.粘证撕, 证号)


@api.get("/api/粘滞情")
def 粘滞情(名键: str = 负粘滞守门.正灌键, 现在: float | None = None):
    return _run(负粘滞守门.粘滞情, 名键, 现在)


@api.get("/api/粘滞核对")
def 粘滞核对(现在: float | None = None):
    return _run(负粘滞守门.析核对粘滞, 现在)
