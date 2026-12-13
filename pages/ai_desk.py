import streamlit as st
import streamlit.components.v1 as components
import urllib.request
import json
import datetime
import time

st.set_page_config(page_title="6-Agent AI 交易圓桌決策台", page_icon="👑", layout="wide")
st.markdown("<style>.block-container{padding:0.4rem;max-width:560px;margin:auto;}footer,#MainMenu{visibility:hidden;}body,.stApp{background:#090b10;color:#e2e8f0;}</style>", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    sym = st.text_input("代號", value="BTC", label_visibility="collapsed", placeholder="輸入 BTC / DOGE / SOL").strip().upper() or "BTC"
with col2:
    run = st.button("🚀 啟動 6 AI 會議", use_container_width=True, type="primary")

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode())

data_pack = None
err_msg = None

if run:
    try:
        k_sym = ("XBT" if sym == "BTC" else sym) + "USDTM"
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
        risk_pct = abs((entry - sl) / entry * 100)

        now = datetime.datetime.utcnow() + datetime.timedelta(hours=8)
        is_weekend = now.weekday() >= 5
        objections = []
        if is_weekend:
            objections.append("今天是週末無量震盪盤，手動開單極易被雙向掃停損")
        if not hot:
            objections.append(f"15m 成交量僅 {vr:.1f} 倍（縮量），小心主力畫假 K 線陷阱")
        if trend == "FLAT":
            objections.append("MA5/10/20 三線打結無方向，此時進場跟猜硬幣沒兩樣")
        if abs(chg) > 8:
            objections.append(f"短線已劇烈波動 {chg:.1f}%，情緒過熱隨時可能反向插針洗盤")
        if not objections:
            objections.append("即便順勢爆量，仍須避開整點換線（52分~03分）瞬間插針")

        passed = (trend != "FLAT") and hot and (not is_weekend)
        f = lambda n: f"{n:,.2f}" if n >= 100 else (f"{n:.4f}" if n >= 1 else f"{n:.5f}")
        data_pack = {
            "sym": sym, "s1": f"${f(px)} ({chg:+.2f}%)",
            "l1": f"鎖定 <b>{sym}/USDT</b>，現價 <b>${f(px)}</b>，短線波段 <b>{chg:+.2f}%</b>。",
            "s2": f"15m量 {vr:.1f}x {'🔥爆量' if hot else '💤縮量'}",
            "l2": f"15分鐘成交量為均量 <b>{vr:.1f} 倍</b>（{'資金明顯表態進場' if hot else '量能不足，小心假突破騙線'}）。",
            "s3": dir_txt,
            "l3": f"均線結構：<b>{dir_txt}</b>（MA5:${f(ma5)} / MA10:${f(ma10)} / MA20:${f(ma20)}）。建議掛限價 <b>${f(entry)}</b>，停損設 <b>${f(sl)}</b>。",
            "s4": f"停損距 {risk_pct:.2f}%",
            "l4": f"停損距離 <b>{risk_pct:.2f}%</b>。強制限制槓桿 <b>≤ 10x 逐倉</b>，嚴禁 50x/75x 賭命倍數，虧損達標即離場不加保證金。",
            "s5": f"提出 {len(objections)} 項反對",
            "l5": f"我反對盲目下單！原因：<b>{'；'.join(objections)}</b>。",
            "sc": "✅ 核准限價埋伏" if passed else "⛔ 駁回！空手觀望",
            "lc": f"正反辯論完畢：<b>{sym}/USDT</b> 符合「平日順勢＋真爆量」。<b>核准執行</b>：請用 ≤10x 槓桿於 <b>${f(entry)}</b> 掛限價單，停損鎖死 <b>${f(sl)}</b>！" if passed else f"採納 05 唱反調惡魔警告！目前 <b>{sym}/USDT</b> 欠缺「平日順勢＋爆量確認」條件，<b>駁回開單請求，強制空手觀望保本</b>！",
            "passed": passed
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
  .arena{{position:relative;width:100%;max-width:540px;height:350px;background:radial-gradient(circle at center,#141a29 0%,#090b10 75%);border:1px solid #1e293b;border-radius:18px;margin-bottom:12px;overflow:hidden;}}
  svg.lines{{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}}
  .node{{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:112px;text-align:center;transition:0.35s;}}
  .avatar{{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:22px;background:#131722;border:2px solid #334155;box-shadow:0 0 15px rgba(0,0,0,0.6);transition:0.35s;}}
  .node.active .avatar{{transform:scale(1.18);box-shadow:0 0 22px var(--c);border-color:var(--c);}}
  .badge{{margin-top:5px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;transition:0.35s;}}
  .node.active .badge{{background:var(--c);color:#000;}}
  .stat{{margin-top:3px;font-size:10px;color:#cbd5e1;background:rgba(15,23,42,0.88);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}}
  .chief{{top:50%;left:50%;width:155px;}}
  .chief .avatar{{width:64px;height:64px;font-size:30px;border-color:#f59e0b;}}
  .n1{{top:18%;left:22%;--c:#38bdf8;}}
  .n2{{top:18%;left:78%;--c:#a855f7;}}
  .n3{{top:80%;left:20%;--c:#10b981;}}
  .n4{{top:80%;left:80%;--c:#f59e0b;}}
  .n5{{top:50%;left:14%;--c:#f43f5e;}}
  .log-box{{width:100%;max-width:540px;display:flex;flex-direction:column;gap:8px;}}
  .log-item{{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#181e2c;border-left:3px solid #475569;animation:fadeIn 0.3s ease;}}
  @keyframes fadeIn{{from{{opacity:0;transform:translateY(4px);}}to{{opacity:1;transform:translateY(0);}}}}
  .verdict{{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}}
</style>
</head>
<body>
  <div class="arena">
    <svg class="lines" viewBox="0 0 540 350">
      <line id="l1" x1="118" y1="63" x2="270" y2="175" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l2" x1="421" y1="63" x2="270" y2="175" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l3" x1="108" y1="280" x2="270" y2="175" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l4" x1="432" y1="280" x2="270" y2="175" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
      <line id="l5" x1="75" y1="175" x2="270" y2="175" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/>
    </svg>
    <div id="n1" class="node n1"><div class="avatar">🤖</div><div class="badge">01 市場雷達</div><div class="stat" id="s1">待命掃描中</div></div>
    <div id="n2" class="node n2"><div class="avatar">👾</div><div class="badge">02 量能偵測</div><div class="stat" id="s2">等待成交量</div></div>
    <div id="n5" class="node n5"><div class="avatar">😈</div><div class="badge">05 唱反調惡魔</div><div class="stat" id="s5">準備挑毛病</div></div>
    <div id="n3" class="node n3"><div class="avatar">🦾</div><div class="badge">03 策略規劃</div><div class="stat" id="s3">均線計算中</div></div>
    <div id="n4" class="node n4"><div class="avatar">🛡️</div><div class="badge">04 風控守衛</div><div class="stat" id="s4">鎖定 ≤10x</div></div>
    <div id="chief" class="node chief" style="--c:#f59e0b;"><div class="avatar">👑</div><div class="badge" style="background:#f59e0b;color:#000;">CHIEF 總管決策</div><div class="stat" id="sc">點擊上方啟動會議</div></div>
  </div>
  <div class="log-box" id="logs">
    <div class="log-item">💡 在上方輸入合約代號（如 <b>BTC</b>、<b>DOGE</b>、<b>SOL</b>），點擊「🚀 啟動 6 AI 會議」，6 隻可愛 AI 機器人就會依序發光連線辯論！</div>
  </div>
<script>
const data = {payload_json};
const err = {err_json};
const sleep = ms => new Promise(r => setTimeout(r, ms));
const logs = document.getElementById('logs');
const addLog = (color, title, text, isVerdict=false) => {{
  const d = document.createElement('div');
  d.className = 'log-item' + (isVerdict ? ' verdict' : '');
  if(!isVerdict) d.style.borderLeftColor = color;
  d.innerHTML = '<b style="color:' + color + '">' + title + '：</b>' + text;
  logs.appendChild(d);
}};

(async () => {{
  if (err) {{
    logs.innerHTML = '';
    addLog('#f43f5e', '⚠️ 查詢失敗', '找不到該合約代號或網路暫時忙碌：' + err);
    return;
  }}
  if (!data) return;
  logs.innerHTML = '';
  document.getElementById('sc').innerText = '召集機器人開會中...';

  const steps = [
    ['n1','l1','#38bdf8','s1',data.s1,'🤖 01 市場雷達',data.l1],
    ['n2','l2','#a855f7','s2',data.s2,'👾 02 量能偵測',data.l2],
    ['n3','l3','#10b981','s3',data.s3,'🦾 03 策略規劃',data.l3],
    ['n4','l4','#f59e0b','s4',data.s4,'🛡️ 04 風控守衛',data.l4],
    ['n5','l5','#f43f5e','s5',data.s5,'😈 05 唱反調惡魔',data.l5]
  ];
  for (const st of steps) {{
    document.getElementById(st[0]).classList.add('active');
    document.getElementById(st[1]).setAttribute('stroke', st[2]);
    document.getElementById(st[3]).innerText = st[4];
    addLog(st[2], st[5], st[6]);
    await sleep(480);
  }}
  document.getElementById('chief').classList.add('active');
  document.getElementById('sc').innerText = data.sc;
  addLog('#fcd34d', '👑 CHIEF 總管最終裁決', data.lc, true);
}})();
</script>
</body>
</html>"""

components.html(html, height=760, scrolling=True)
