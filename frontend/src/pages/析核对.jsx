import React, { useEffect, useState } from "react";
import { api } from "../api.js";

export default function 析核对() {
  const [k, setK] = useState(null);
  const [拦, set拦] = useState([]);
  const [错, set错] = useState("");
  const 刷 = async () => {
    try {
      setK(await api("/api/析核对"));
      set拦(await api("/api/列表/粘滞拦截账"));
    } catch (e) { set错(e.message); }
  };
  useEffect(() => { 刷(); }, []);
  const 半截 = async () => {
    set错("");
    try {
      await api("/api/半截回填", { method: "POST", body: "{}" });
      刷();
    } catch (e) { set错(e.message); }
  };
  return (
    <div className="卡">
      <h2>析核对</h2>
      <div className="行">
        <button className="珀" onClick={刷}>再核一次</button>
        <button className="次" onClick={半截}>半截回填</button>
      </div>
      {错 && <div className="错">{错}</div>}
      {k && (
        <ul className="徽">
          <li className={k.核对位 === "通过" ? "" : "危"}><b>{k.核对位}</b><span>核对位</span></li>
          <li><b>{k.正格活}</b><span>正格活</span></li>
          <li><b>{k.负格活}</b><span>负格活</span></li>
          <li><b>{k.权威可答}</b><span>权威可答</span></li>
          <li><b>{k.命中行}</b><span>命中行</span></li>
          <li><b>{String(k.半截脏)}</b><span>半截脏</span></li>
          <li className={k.粘滞违规 ? "危" : ""}><b>{k.粘滞违规 ? "违" : "齐"}</b><span>粘滞合规</span></li>
        </ul>
      )}
      {k?.粘滞行 && (
        <table>
          <thead>
            <tr>
              <th>名键</th><th>粘滞世代</th><th>粘滞证有无</th><th>证号</th>
              <th>粘阈号</th><th>正负态</th><th>合规</th>
            </tr>
          </thead>
          <tbody>
            {k.粘滞行.map((r) => (
              <tr key={r.名键} className={r.合规 ? "" : "粘行"}>
                <td>{r.名键}</td>
                <td>{r.粘滞世代}</td>
                <td>{r.粘滞证有无}</td>
                <td>{r.证号 || "—"}</td>
                <td>{r.粘阈号 || "—"}</td>
                <td>{r.正负态}</td>
                <td>{r.合规 ? "合规" : "红"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      {拦.length > 0 && (
        <div className="粘区">
          <h3>被粘滞压住的正灌（审计）</h3>
          <table>
            <thead>
              <tr><th>拦截号</th><th>名键</th><th>粘阈号</th><th>粘滞世代</th><th>证号</th><th>被压问号</th></tr>
            </thead>
            <tbody>
              {拦.map((r) => (
                <tr key={r.拦截号} className="粘行">
                  <td>{r.拦截号}</td>
                  <td>{r.名键}</td>
                  <td>{r.粘阈号}</td>
                  <td>{r.粘滞世代}</td>
                  <td>{r.证号 || "缺证"}</td>
                  <td>{r.被压问号 || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
