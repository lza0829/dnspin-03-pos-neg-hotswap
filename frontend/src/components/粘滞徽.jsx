import React, { useEffect, useState } from "react";
import { api } from "../api.js";

/**
 * 粘滞徽：负缓存格页与析情屏共用同一取数口径（/api/粘滞情）。
 * 跟负缓刷新：调用方传入 刷新键 变化时重新取数。
 */
export function 粘滞徽({ 名键 = "svc.nx", 刷新键 }) {
  const [情, set情] = useState(null);
  const [错, set错] = useState("");
  useEffect(() => {
    let 活 = true;
    api(`/api/粘滞情?名键=${encodeURIComponent(名键)}`)
      .then((x) => 活 && set情(x))
      .catch((e) => 活 && set错(e.message));
    return () => { 活 = false; };
  }, [名键, 刷新键]);
  if (错) return <div className="错">粘滞徽：{错}</div>;
  if (!情) return null;
  const 粘 = 情.粘滞态 === "粘";
  return (
    <ul className="徽">
      <li className={粘 ? "危" : ""}>
        <b>{粘 ? "粘" : "解"}</b><span>负粘滞态</span>
      </li>
      <li><b>{情.粘滞世代}</b><span>粘滞世代</span></li>
      <li><b className="阈">{情.粘阈号 || "—"}</b><span>粘阈号</span></li>
      <li><b>{情.证号 || "无"}</b><span>粘滞证</span></li>
      <li><b>{情.负活}</b><span>负格活</span></li>
      <li><b>{情.正活}</b><span>正格活</span></li>
      <li><b>{情.拦截数}</b><span>被压正灌</span></li>
      <li className={情.缺证 ? "危" : ""}>
        <b>{情.缺证 ? "缺证" : "齐"}</b><span>粘滞证栏</span>
      </li>
    </ul>
  );
}
