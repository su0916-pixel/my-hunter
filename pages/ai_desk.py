import streamlit as st
import streamlit.components.v1 as components
import urllib.request
import json
import datetime
import time

st.set_page_config(page_title="BTC/ETH 6-Agent AI 全球圓桌決策台", page_icon="🌍", layout="wide")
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
        host = "api-futures." + "kucoin" + ".com"
        base = f"https://{host}/api/v1/"
        tk = fetch_json(base + f"ticker?symbol={k_sym}")["data"]
        t_to = int(time.time() * 1000)
        t_from = t_to - 25 * 15 * 60 * 1000
        candles = fetch_json(base + f"kline/query?symbol={k_sym}&granularity=15&from={t_from}&to={t_to}")["data"]

        px = float(tk["price"])
        cls = [float(k[4]) for k in candles]
        vols = [float(k[5]) for k in candles]
        o_old = cls[0] if cls else px
        chg = (px - o_old) / o_old * 100

        ma5 = sum(cls[-5:]) / 5
        ma10 = sum(cls[-10:]) / 10
        ma20 = sum(cls[-20:]) / 20
        avg_v = sum(vols[-11:-1]) / 10
        cur_v = max(vols[-1], vols[-2])
        vr = cur_v / avg_v if avg_v > 0 else 1.0
        hot = vr >= 1.8

        trend = "BULL" if (ma5 > ma10 > ma20) else ("BEAR" if (ma5 < ma10 < ma20) else "FLAT")
        dir_txt = "多頭排列(回踩MA10多)" if trend == "BULL" else ("空頭排列(反彈MA10空)" if trend == "BEAR" else "均線糾纏打結")
        entry = ma10 if trend in ("BULL", "BEAR") else px
        sl = ma20 * 0.992 if trend == "BULL" else (ma20 * 1.008 if trend == "BEAR" else px * 0.985)
        tp = entry * (1.035 if trend == "BULL" else 0.965)
        risk_pct = max(abs((entry - sl) / entry * 100), 0.3)

        max_loss_u = round(cap * 0.10, 2)
        lev = 10
        pos_val = max_loss_u / (risk_pct / 100)
        margin_u = round(min(pos_val / lev, cap * 0.35), 2)

        now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
        is_weekend = now.weekday() >= 5
        objections = []
        if is_weekend:
            objections.append("今天是週末無量震盪盤，手動開單極易被雙向掃停損")
        if not hot:
            objections.append(f"15m 成交量僅 {vr:.1f} 倍（縮量），小心主力畫假 K 線陷阱")
        if trend == "FLAT":
            objections.append("MA5/10/20 三線打結無方向，此時進場跟猜硬幣沒兩樣")
        if abs(chg) > 6:
            objections.append(f"短線已劇烈波動 {chg:.1f}%，情緒過熱隨時可能反向插針洗盤")
        if now.hour >= 22 or now.hour <= 3:
            objections.append("目前為美股開盤或深夜劇烈掃盤時段，插針風險極高")
        if not objections:
            objections.append("即便順勢爆量，仍須避開整點換線（52分~03分）瞬間插針")

        passed = (trend != "FLAT") and hot and (not is_weekend)
        okx_host = "www." + "okx" + ".com"
        okx_url = f"https://{okx_host}/trade-swap/{sym.lower()}-usdt-swap"
        data_pack = {
            "sym": sym, "okx": okx_url, "passed": passed,
            "s1": f"${px:,.2f} ({chg:+.2f}%)",
            "l1": f"鎖定 <b>{sym}/USDT</b>，現價 <b>${px:,.2f}</b>，短線波段 <b>{chg:+.2f}%</b>。",
            "s2": f"15m量 {vr:.1f}x {'🔥爆量' if hot else '💤縮量'}",
            "l2": f"15分鐘成交量為均量 <b>{vr:.1f} 倍</b>（{'資金明顯表態進場' if hot else '量能不足，小心假突破騙線'}）。",
            "s3": dir_txt,
            "l3": f"均線結構：<b>{dir_txt}</b>（MA5:${ma5:,.2f} / MA10:${ma10:,.2f} / MA20:${ma20:,.2f}）。限價點 <b>${entry:,.2f}</b>｜止盈 <b>${tp:,.2f}</b>｜停損 <b>${sl:,.2f}</b>。",
            "s4": f"下 {margin_u}U (10x)",
            "l4": f"依本金 <b>{cap:.0f} U</b> 精算：單筆最多只准下 <b>{margin_u} USDT 保證金（開 10x 逐倉）</b>，停損距離 {risk_pct:.2f}%，打到停損最多只賠 <b>{max_loss_u} U</b>。",
            "s5": f"提出 {len(objections)} 項反對",
            "l5": f"我反對盲目下單！原因：<b>{'；'.join(objections)}</b>。",
            "sc": "✅ 核准限價埋伏" if passed else "⛔ 駁回！空手觀望",
            "lc": f"正反辯論完畢：<b>{sym}/USDT</b> 符合「平日順勢＋真爆量」。<b>核准執行</b>：請用 <b>{margin_u} U (10x逐倉)</b> 於 <b>${entry:,.2f}</b> 掛限價單，停損鎖死 <b>${sl:,.2f}</b>！" if passed else f"採納 05 唱反調惡魔警告！目前 <b>{sym}/USDT</b> 欠缺「平日順勢＋爆量確認」條件，<b>駁回開單請求，強制空手觀望保本</b>！"
        }
    except Exception as e:
        err_msg = str(e)

payload_json = json.dumps(data_pack, ensure_ascii=False)
err_json = json.dumps(err_msg, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<style>
  *{{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;}}
  body{{background:#090b10;color:#e2e8f0;display:flex;flex-direction:column;align-items:center;padding:4px;}}
  .arena{{position:relative;width:100%;max-width:540px;height:375px;background:radial-gradient(circle at center,#0f172a 0%,#06080d 80%);border:1px solid #1e293b;border-radius:18px;margin-bottom:12px;overflow:hidden;transition:0.4s;}}
  .arena.pass{{border-color:#00f59b;box-shadow:0 0 25px rgba(0,245,155,0.25);}}
  .arena.reject{{border-color:#f43f5e;box-shadow:0 0 25px rgba(244,63,94,0.22);}}
  .globe-wrap{{position:absolute;top:52%;left:50%;transform:translate(-50%,-50%);width:240px;height:240px;pointer-events:none;opacity:0.42;}}
  .globe-spin{{animation:spinGlobe 28s linear infinite;transform-origin:120px 120px;}}
  @keyframes spinGlobe{{0%{{transform:rotate(0deg);}}100%{{transform:rotate(360deg);}}}}
  svg.lines{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}}
  .node{{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:115px;text-align:center;transition:0.35s;z-index:2;}}
  .avatar{{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:21px;background:#131722;border:2px solid #334155;box-shadow:0 0 15px rgba(0,0,0,0.8);transition:0.35s;}}
  .node.active .avatar{{transform:scale(1.15);box-shadow:0 0 22px var(--c);border-color:var(--c);}}
  .badge{{margin-top:4px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;transition:0.35s;}}
  .node.active .badge{{background:var(--c);color:#000;}}
  .stat{{margin-top:3px;font-size:10px;color:#cbd5e1;background:rgba(15,23,42,0.92);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}}
  .chief{{top:52%;left:50%;width:165px;z-index:3;}}
  .chief .avatar{{width:62px;height:62px;font-size:28px;border-color:#f59e0b;background:rgba(19,23,34,0.9);}}
  .n1{{top:21%;left:22%;--c:#38bdf8;}}
  .n2{{top:21%;left:78%;--c:#a855f7;}}
  .n3{{top:82%;left:21%;--c:#10b981;}}
  .n4{{top:82%;left:79%;--c:#f59e0b;}}
  .n5{{top:52%;left:13%;--c:#f43f5e;}}
  .log-box{{width:100%;max-width:540px;display:flex;flex-direction:column;gap:8px;}}
  .log-item{{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#181e2c;border-left:3px solid #475569;animation:fadeIn 0.3s ease;}}
  @keyframes fadeIn{{from{{opacity:0;transform:translateY(4px);}}to{{opacity:1;transform:translateY(0);}}}}
  .verdict{{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}}
  .okx-go{{display:inline-block;margin-top:8px;padding:6px 14px;border-radius:8px;background:linear-gradient(135deg,#00f59b,#059669);color:#000;font-weight:900;text-decoration:none;font-size:12px;}}
</style>
</head>
<body>
  <div id="arena" class="arena">
    <svg class="globe-wrap" viewBox="0 0 240 240">
      <defs>
        <radialGradient id="gGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.45"/>
          <stop offset="70%" stop-color="#0284c7" stop-opacity="0.18"/>
          <stop offset="100%" stop-color="#090b10" stop-opacity="0"/>
        </radialGradient>
      </defs>
      <circle cx="120" cy="120" r="110" fill="url(#gGlow)"/>
      <circle cx="120" cy="120" r="88" fill="none" stroke="#38bdf8" stroke-width="1.3"/>
      <g class="globe-spin" stroke="#38bdf8" stroke-width="0.9" fill="none">
        <ellipse cx="120" cy="120" rx="88" ry="26"/>
        <ellipse cx="120" cy="120" rx="88" ry="56"/>
        <ellipse cx="120" cy="120" rx="26" ry="88"/>
        <ellipse cx="120" cy="120" rx="58" ry="88"/>
        <line x1="32" y1="120" x2="208" y2="120"/>
        <line x1="120" y1="32" x2="120" y2="208"/>
        <circle cx="85" cy="82" r="2.5" fill="#00f59b"/>
        <circle cx="156" cy="95" r="2.5" fill="#f59e0b"/>
        <circle cx="142" cy="148" r="2.5" fill="#38bdf8"/>
        <circle cx="92" cy="145" r="2.5" fill="#a855f7"/>
      </g>
    </svg>
    <svg class="lines" viewBox="0 0 540 375">
      <line id="l1" x1="118" y1="79" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l2" x1="421" y1="79" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l3" x1="113" y1="307" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l4" x1="426" y1="307" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l5" x1="70" y1="195" x2="270" y2="195" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <circle id="pulse" cx="270" cy="195" r="0" fill="#fff"/>
    </svg>
    <div id="n1" class="node n1"><div class="avatar">🤖</div><div class="badge">01 市場雷達</div><div class="stat" id="s1">待命掃描中</div></div>
