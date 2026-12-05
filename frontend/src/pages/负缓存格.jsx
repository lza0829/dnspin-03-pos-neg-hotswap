import React, { useEffect, useState } from "react";
import { api } from "../api.js";
import { 粘滞徽 } from "../components/粘滞徽.jsx";

export default function 负缓存格() {
  const [rows, setRows] = useState([]);
  const [错, set错] = useState("");
  const [刷新键, set刷新键] = useState(0);
  const [名键, set名键] = useState("svc.nx");
  const 刷 = () => api("/api/列表/负缓存格").then((r) => {
    setRows(r);
    set刷新键((k) => k + 1);          // 粘滞徽跟负格同刷
    const 己 = r.find((x) => x.名键 === 名键);
    if (!己 && r[0]) set名键(r[0].名键);
  }).catch((e) => set错(e.message));
  useEffect(() => { 刷(); }, []);
  const 翻 = async () => {
    set错("");
    try {
      await api("/api/粘滞翻转", { method: "POST", body: JSON.stringify({ 名键 }) });
      await 刷();
    } catch (e) { set错(e.message); }
  };
  const 灌 = async () => {
    set错("");
    try {
      await api("/api/正灌", { method: "POST", body: JSON.stringify({ 名键 }) });
      await 刷();
    } catch (e) { set错(e.message); }
  };
  const 撕 = async (证号) => {
    set错("");
    try {
      await api(`/api/粘证撕?证号=${encodeURIComponent(证号)}`, { method: "POST" });
      await 刷();
    } catch (e) { set错(e.message); }
  };
  const cols = rows[0] ? Object.keys(rows[0]) : [];
  const 有粘 = (r) => Number(r.粘滞世代) > 0;
  return (
    <div className="卡">
      <h2>负缓存格</h2>
      <p className="副">负粘滞归本页主写：粘滞世代 / 粘滞证号只由负格钉。</p>
      <div className="行">
        <button className="危" onClick={翻}>粘滞翻转（红）</button>
        <button className="珀" onClick={灌}>正灌（绿）</button>
        <button className="次" onClick={刷}>刷新</button>
      </div>
      {错 && <div className="错">{错}</div>}
      <粘滞徽 名键={名键} 刷新键={刷新键} />
      <table>
        <thead><tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr></thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className={有粘(r) ? "粘行" : ""} onClick={() => set名键(r.名键)}>
              {cols.map((c) => (
                <td key={c}>
                  {c === "粘滞证号" && r[c] ? (
                    <span title="撕证（不解放世代）">
                      {String(r[c])}{" "}
                      <button className="次 小" onClick={(e) => { e.stopPropagation(); 撕(r[c]); }}>撕</button>
                    </span>
                  ) : String(r[c])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

