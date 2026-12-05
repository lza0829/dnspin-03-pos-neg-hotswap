import React, { useEffect, useState } from "react";
import { api } from "../api.js";
import { 粘滞徽 } from "../components/粘滞徽.jsx";

export default function 析情屏() {
  const [g, setG] = useState(null);
  const [错, set错] = useState("");
  const [刷新键, set刷新键] = useState(0);
  const 刷 = async () => {
    try {
      const 概况 = await api("/api/情概况");
      setG(概况);
      // 粘滞徽刷新跟负缓：取负格整表做签名，世代/证号任一变动即重取
      const 负 = await api("/api/列表/负缓存格");
      const 签名 = 负
        .map((r) => `${r.格号}:${r.态}:${r.粘滞世代}:${r.粘滞证号 || ""}`)
        .sort()
        .join("|");
      set刷新键(签名);
    } catch (e) { set错(e.message); }
  };
  useEffect(() => { 刷(); }, []);
  const 跑 = async (path, body = {}) => {
    set错("");
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      await 刷();
    } catch (e) { set错(e.message); }
  };
  return (
    <div className="卡">
      <p className="英雄">析钉</p>
      <p className="副">查询入池，正负缓存落格，寿期扫废，权威回填对拍。</p>
      <div className="行">
        <button className="珀" onClick={() => 跑("/api/清场归零")}>清场归零</button>
        <button onClick={() => 跑("/api/灌一撮问询")}>灌一撮问询</button>
        <button className="危" onClick={() => 跑("/api/粘滞翻转", { 名键: "svc.nx" })}>粘滞翻转（红）</button>
        <button onClick={() => 跑("/api/正灌", { 名键: "svc.nx" })}>正灌（绿）</button>
        <button className="次" onClick={刷}>刷新</button>
      </div>
      {错 && <div className="错">{错}</div>}
      {g && (
        <ul className="徽">
          <li><b>{g.问询}</b><span>问询</span></li>
          <li><b>{g.正活}</b><span>正格活</span></li>
          <li><b>{g.负活}</b><span>负格活</span></li>
          <li><b>{g.命中}</b><span>命中账</span></li>
          <li><b>{g.权威开}</b><span>权威开</span></li>
          <li><b>{g.空桩}</b><span>空桩</span></li>
        </ul>
      )}
      {g?.粘滞 && (
        <div className="粘区">
          <h3>负粘滞</h3>
          <粘滞徽 名键={g.粘滞.名键} 刷新键={刷新键} />
        </div>
      )}
    </div>
  );
}
