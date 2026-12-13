import streamlit as st
import streamlit.components.v1 as components
import urllib.request
import json
import datetime
import time

st.set_page_config(page_title="BTC/ETH 6-Agent AI 全球圓桌", page_icon="🌍", layout="wide")
st.markdown("<style>.block-container{padding:0.4rem;max-width:560px;margin:auto;}footer,#MainMenu{visibility:hidden;}body,.stApp{background:#090b10;color:#e2e8f0;}</style>", unsafe_allow_html=True)

c1, c2, c3 = st.columns([1.2, 1.2, 1.3])
with c1:
    btn_btc = st.button("₿ 審核 BTC", use_container_width=True, type="primary")
with c2:
    btn_eth = st.button("Ξ 審核 ETH", use_container_width=True, type="primary")
with c3:
    cap = st.number_input("本金(U)", min_value=5.0, max_value=100000.0, value=30.0, step=5.0, label_visibility="collapsed")

sym = "ETH" if btn_eth else ("BTC" if btn_btc else None)

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode())

data_pack = None
err_msg = None

if sym:
    try:
        k_sym = ("XBT" if sym == "BTC" else "ETH") + "USDTM"
        base = "https://api-futures." + "kucoin" + ".com/api/v1/"
        tk = fetch_json(base + f"ticker?symbol={k_sym}")["data"]
        t_to = int(time.time() * 1000)
        candles = fetch_json(base + f"kline/query?symbol={k_sym}&granularity=15&from={t_to - 22500000}&to={t_to}")["data"]

        px = float(tk["price"])
        cls = [float(k[4]) for k in candles]
        vols = [float(k[5]) for k in candles]
        chg = (px - cls[0]) / cls[0] * 100 if cls else 0

        ma5, ma10, ma20 = sum(cls[-5:]) / 5, sum(cls[-10:]) / 10, sum(cls[-20:]) / 20
        avg_v = sum(vols[-11:-1]) / 10
        vr = max(vols[-1], vols[-2]) / avg_v if avg_v > 0 else 1.0
        hot = vr >= 1.8

        trend = "BULL" if (ma5 > ma10 > ma20) else ("BEAR" if (ma5 < ma10 < ma20) else "FLAT")
        dir_txt = "多頭排列(回踩MA10多)" if trend == "BULL" else ("空頭排列(反彈MA10空)" if trend == "BEAR" else "均線糾纏打結")
        entry = ma10 if trend in ("BULL", "BEAR") else px
        sl = ma20 * 0.992 if trend == "BULL" else (ma20 * 1.008 if trend == "BEAR" else px * 0.985)
        tp = entry * (1.035 if trend == "BULL" else 0.965)
        risk_pct = max(abs((entry - sl) / entry * 100), 0.3)

        max_loss_u = round(cap * 0.10, 2)
        margin_u = round(min((max_loss_u / (risk_pct / 100)) / 10, cap * 0.35), 2)

        now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
        is_weekend = now.weekday() >= 5
        objs = []
        if is_weekend:
            objs.append("今天是週末無量震盪盤，手動開單極易被雙向掃停損")
        if not hot:
            objs.append(f"15m 成交量僅 {vr:.1f} 倍（縮量），小心主力畫假 K 線陷阱")
        if trend == "FLAT":
            objs.append("MA5/10/20 三線打結無方向，此時進場跟猜硬幣沒兩樣")
        if abs(chg) > 6:
            objs.append(f"短線已劇烈波動 {chg:.1f}%，情緒過熱隨時可能反向插針")
        if not objs:
            objs.append("即便順勢爆量，仍須避開整點換線（52分~03分）瞬間插針")

        passed = (trend != "FLAT") and hot and (not is_weekend)
        okx_url = "https://www." + "okx" + f".com/trade-swap/{sym.lower()}-usdt-swap"
        data_pack = {
            "sym": sym, "okx": okx_url, "passed": passed,
            "s1": f"${px:,.2f} ({chg:+.2f}%)", "l1": f"鎖定 {sym}/USDT，現價 ${px:,.2f}（{chg:+.2f}%）。",
            "s2": f"15m量 {vr:.1f}x {'🔥爆量' if hot else '💤縮量'}", "l2": f"15m量為均量 {vr:.1f} 倍（{'資金表態' if hot else '量能不足防騙線'}）。",
            "s3": dir_txt, "l3": f"{dir_txt}（MA5:${ma5:,.2f} / MA10:${ma10:,.2f}）。限價 ${entry:,.2f}｜止盈 ${tp:,.2f}｜停損 ${sl:,.2f}。",
            "s4": f"下 {margin_u}U (10x)", "l4": f"本金 {cap:.0f}U 精算：最多下 {margin_u}U 保證金（10x逐倉），停損最多賠 {max_loss_u}U。",
            "s5": f"提出 {len(objs)} 項反對", "l5": f"我反對盲目下單！{'；'.join(objs)}。",
            "sc": "✅ 核准限價埋伏" if passed else "⛔ 駁回！空手觀望",
            "lc": f"核准執行：用 {margin_u}U (10x) 於 ${entry:,.2f} 掛限價，停損 ${sl:,.2f}！" if passed else "採納唱反調惡魔警告！駁回開單請求，強制空手觀望保本！"
        }
    except Exception as e:
        err_msg = str(e)
css_txt = """
*{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,sans-serif;}body{background:#090b10;color:#e2e8f0;display:flex;flex-direction:column;align-items:center;padding:4px;}
.arena{position:relative;width:100%;max-width:540px;height:375px;background:radial-gradient(circle at center,#0f172a 0%,#06080d 80%);border:1px solid #1e293b;border-radius:18px;margin-bottom:12px;overflow:hidden;transition:0.4s;}
.arena.pass{border-color:#00f59b;box-shadow:0 0 25px rgba(0,245,155,0.25);}.arena.reject{border-color:#f43f5e;box-shadow:0 0 25px rgba(244,63,94,0.22);}
.gw{position:absolute;top:52%;left:50%;transform:translate(-50%,-50%);width:240px;height:240px;pointer-events:none;opacity:0.48;}
.gs{animation:spin 24s linear infinite;transform-origin:120px 120px;}@keyframes spin{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}
svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}
.node{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:115px;text-align:center;transition:0.35s;z-index:2;}
.av{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:21px;background:#131722;border:2px solid #334155;transition:0.35s;}
.node.active .av{transform:scale(1.15);box-shadow:0 0 22px var(--c);border-color:var(--c);}
.bg{margin-top:4px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;}
.node.active .bg{background:var(--c);color:#000;}
.st{margin-top:3px;font-size:10px;color:#cbd5e1;background:rgba(15,23,42,0.92);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}
.chief{top:52%;left:50%;width:165px;z-index:3;}.chief .av{width:62px;height:62px;font-size:28px;border-color:#f59e0b;background:rgba(19,23,34,0.9);}
.n1{top:21%;left:22%;--c:#38bdf8;}.n2{top:21%;left:78%;--c:#a855f7;}.n3{top:82%;left:21%;--c:#10b981;}.n4{top:82%;left:79%;--c:#f59e0b;}.n5{top:52%;left:13%;--c:#f43f5e;}
.logs{width:100%;max-width:540px;display:flex;flex-direction:column;gap:8px;}.li{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#181e2c;border-left:3px solid #475569;}
.vd{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}
.go{display:inline-block;margin-top:8px;padding:6px 14px;border-radius:8px;background:linear-gradient(135deg,#00f59b,#059669);color:#000;font-weight:900;text-decoration:none;font-size:12px;}
"""

svg_globe = '<svg class="gw" viewBox="0 0 240 240"><circle cx="120" cy="120" r="92" fill="rgba(2,132,199,0.16)" stroke="#38bdf8" stroke-width="1.4"/><g class="gs" stroke="#38bdf8" stroke-width="0.9" fill="none"><ellipse cx="120" cy="120" rx="92" ry="28"/><ellipse cx="120" cy="120" rx="92" ry="60"/><ellipse cx="120" cy="120" rx="28" ry="92"/><ellipse cx="120" cy="120" rx="60" ry="92"/><line x1="28" y1="120" x2="212" y2="120"/><line x1="120" y1="28" x2="120" y2="212"/><circle cx="85" cy="82" r="3" fill="#00f59b"/><circle cx="156" cy="95" r="3" fill="#f59e0b"/><circle cx="142" cy="148" r="3" fill="#38bdf8"/><circle cx="92" cy="145" r="3" fill="#a855f7"/></g></svg>'
svg_lines = '<svg class="lines" viewBox="0 0 540 375"><line id="l1" x1="118" y1="79" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l2" x1="421" y1="79" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l3" x1="113" y1="307" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l4" x1="426" y1="307" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l5" x1="70" y1="195" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><circle id="pulse" cx="270" cy="195" r="0" fill="#fff"/></svg>'

nodes_html = (
    '<div id="n1" class="node n1"><div class="av">🤖</div><div class="bg">01 市場雷達</div><div class="st" id="s1">待命掃描中</div></div>'
    '<div id="n2" class="node n2"><div class="av">👾</div><div class="bg">02 量能偵測</div><div class="st" id="s2">等待成交量</div></div>'
    '<div id="n5" class="node n5"><div class="av">😈</div><div class="bg">05 唱反調惡魔</div><div class="st" id="s5">準備挑毛病</div></div>'
    '<div id="n3" class="node n3"><div class="av">🦾</div><div class="bg">03 策略規劃</div><div class="st" id="s3">均線計算中</div></div>'
    '<div id="n4" class="node n4"><div class="av">🛡️</div><div class="bg">04 風控守衛</div><div class="st" id="s4">倉位精算中</div></div>'
    '<div id="chief" class="node chief" style="--c:#f59e0b;"><div class="av">👑</div><div class="bg" style="background:#f59e0b;color:#000;">CHIEF 總管決策</div><div class="st" id="sc">點擊上方 BTC 或 ETH</div></div>'
)

js_body = f"""
const data = {json.dumps(data_pack, ensure_ascii=False)};
const err = {json.dumps(err_msg, ensure_ascii=False)};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const logs = document.getElementById("logs");

function beep(f, d, t) {{
  try {{
    const c = new (window.AudioContext || window.webkitAudioContext)(), o = c.createOscillator(), g = c.createGain();
    o.type = t || "sine"; o.frequency.value = f;
    g.gain.setValueAtTime(0.08, c.currentTime);
    g.gain.exponentialRampToValueAtTime(0.001, c.currentTime + d);
    o.connect(g); g.connect(c.destination); o.start(); o.stop(c.currentTime + d);
  }} catch(e) {{}}
}}

async function orb(x, y, col) {{
  const p = document.getElementById("pulse");
  p.setAttribute("fill", col); p.setAttribute("r", "5");
  for (let i = 0; i <= 10; i++) {{
    p.setAttribute("cx", x + (270 - x) * (i / 10));
    p.setAttribute("cy", y + (195 - y) * (i / 10));
    await sleep(22);
  }}
  p.setAttribute("r", "0");
}}

function log(col, ti, tx, vd, url) {{
  const d = document.createElement("div");
  d.className = "li" + (vd ? " vd" : "");
  if (!vd) d.style.borderLeftColor = col;
  const b = document.createElement("b");
  b.style.color = col; b.textContent = ti + "：";
  d.appendChild(b);
  d.appendChild(document.createTextNode(tx));
  if (vd && url) {{
    d.appendChild(document.createElement("br"));
    const a = document.createElement("a");
    a.className = "go"; a.href = url; a.target = "_blank";
    a.textContent = "⚡ 前往 OKX 開單 (" + data.sym + "/USDT)";
    d.appendChild(a);
  }}
  logs.appendChild(d);
}}

(async () => {{
  if (err) {{ logs.innerHTML = ""; log("#f43f5e", "⚠️ 查詢失敗", err, false, ""); return; }}
  if (!data) return;
  logs.innerHTML = "";
  document.getElementById("sc").textContent = "召集機器人開會中...";
  const st = [
    ["n1","l1","#38bdf8","s1",data.s1,"🤖 01 市場雷達",data.l1,118,79,440],
    ["n2","l2","#a855f7","s2",data.s2,"👾 02 量能偵測",data.l2,421,79,520],
    ["n3","l3","#10b981","s3",data.s3,"🦾 03 策略規劃",data.l3,113,307,600],
    ["n4","l4","#f59e0b","s4",data.s4,"🛡️ 04 風控守衛",data.l4,426,307,680],
    ["n5","l5","#f43f5e","s5",data.s5,"😈 05 唱反調惡魔",data.l5,70,195,330]
  ];
  for (const x of st) {{
    document.getElementById(x.at(0)).classList.add("active");
    document.getElementById(x.at(1)).setAttribute("stroke", x.at(2));
    document.getElementById(x.at(3)).textContent = x.at(4);
    beep(x.at(9), 0.12, "triangle");
    log(x.at(2), x.at(5), x.at(6), false, "");
    await orb(x.at(7), x.at(8), x.at(2));
    await sleep(220);
  }}
  document.getElementById("chief").classList.add("active");
  document.getElementById("sc").textContent = data.sc;
  document.getElementById("arena").classList.add(data.passed ? "pass" : "reject");
  if (data.passed) beep(880, 0.25, "sine"); else beep(180, 0.35, "sawtooth");
  log("#fcd34d", "👑 CHIEF 總管最終裁決", data.lc, true, data.passed ? data.okx : "");
}})();
"""

full_html = f'<!DOCTYPE html><html><head><meta charset="UTF-8"><style>{css_txt}</style></head><body><div id="arena" class="arena">{svg_globe}{svg_lines}{nodes_html}</div><div class="logs" id="logs"><div class="li">🌍 設定本金（預設 30U），點 ₿ 審核 BTC 或 Ξ 審核 ETH，6 隻小機器人將環繞旋轉地球發射光球開會！</div></div><script>{js_body}<' + '/script></body></html>'
components.html(full_html, height=790, scrolling=True)
