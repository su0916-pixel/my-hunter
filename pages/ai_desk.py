import streamlit as st
import streamlit.components.v1 as components
import urllib.request
import json
import datetime
import time

st.set_page_config(page_title="BTC/ETH 7-Agent 宇宙圓桌決策台", page_icon="🌍", layout="wide")
st.markdown("<style>.block-container{padding-top:3.2rem!important;padding-left:0.5rem!important;padding-right:0.5rem!important;max-width:540px;margin:auto;}footer,#MainMenu{visibility:hidden;}body,.stApp{background:#05070c;color:#e2e8f0;}</style>", unsafe_allow_html=True)

qp = st.query_params
sym = qp.get("s", None)
cap = float(qp.get("c", "30"))

st.markdown(f"""
<form method="get" style="display:flex;gap:6px;align-items:center;width:100%;margin-bottom:6px;">
  <input name="c" type="number" step="5" min="5" value="{cap:.0f}" style="width:68px;background:#131926;border:1px solid #334155;color:#fcd34d;padding:8px 6px;border-radius:8px;font-weight:900;font-size:13px;text-align:center;" title="本金(U)">
  <button name="s" value="BTC" type="submit" style="flex:1;background:linear-gradient(135deg,#f59e0b,#d97706);color:#000;border:none;padding:9px 4px;border-radius:8px;font-weight:900;font-size:13px;cursor:pointer;">₿ 審核BTC</button>
  <button name="s" value="ETH" type="submit" style="flex:1;background:linear-gradient(135deg,#38bdf8,#0284c7);color:#000;border:none;padding:9px 4px;border-radius:8px;font-weight:900;font-size:13px;cursor:pointer;">Ξ 審核ETH</button>
</form>
""", unsafe_allow_html=True)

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

        fng_val, fng_cls = 50, "中性"
        try:
            fng = fetch_json("https://api." + "alternative" + ".me/fng/?limit=1")["data"][0]
            fng_val = int(fng["value"])
            fng_cls = "極度恐慌" if fng_val < 25 else ("恐慌" if fng_val < 45 else ("極度貪婪" if fng_val > 75 else ("貪婪" if fng_val > 55 else "中性")))
        except Exception:
            pass

        px = float(tk["price"])
        cls = [float(k[4]) for k in candles]
        vols = [float(k[5]) for k in candles]
        chg = (px - cls[0]) / cls[0] * 100 if cls else 0
        hi, lo = max(cls), min(cls)
        pos_pct = ((px - lo) / (hi - lo) * 100) if hi > lo else 50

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
        if fng_val > 75 and trend == "BULL":
            objs.append(f"全網恐懼貪婪指數達 {fng_val}（極度貪婪），追高極易被主力倒貨")
        if not objs:
            objs.append("即便順勢爆量，仍須避開整點換線（52分~03分）瞬間插針")

        passed = (trend != "FLAT") and hot and (not is_weekend)
        okx_url = "https://www." + "okx" + f".com/trade-swap/{sym.lower()}-usdt-swap"
        data_pack = {
            "sym": sym, "okx": okx_url, "passed": passed,
            "s1": f"${px:,.2f} ({chg:+.2f}%)", "l1": f"鎖定 {sym}/USDT，現價 ${px:,.2f}（短線 {chg:+.2f}%）。",
            "s2": f"15m量 {vr:.1f}x {'🔥爆量' if hot else '💤縮量'}", "l2": f"15m量為均量 {vr:.1f} 倍（{'資金表態' if hot else '量能不足防騙線'}）。",
            "s3": dir_txt, "l3": f"{dir_txt}（MA5:${ma5:,.2f} / MA10:${ma10:,.2f}）。限價 ${entry:,.2f}｜止盈 ${tp:,.2f}｜停損 ${sl:,.2f}。",
            "s4": f"下 {margin_u}U (10x)", "l4": f"本金 {cap:.0f}U 精算：最多下 {margin_u}U 保證金（10x逐倉），停損最多賠 {max_loss_u}U。",
            "s5": f"提出 {len(objs)} 項反對", "l5": f"我反對盲目下單！{'；'.join(objs)}。",
            "s6": f"貪婪{fng_val}｜區間{pos_pct:.0f}%", "l6": f"全網情緒指數 {fng_val}（{fng_cls}），現價位於近期高低區間 {pos_pct:.0f}% 位置。",
            "sc": "✅ 核准限價埋伏" if passed else "⛔ 駁回！空手觀望",
            "lc": f"核准執行：用 {margin_u}U (10x) 於 ${entry:,.2f} 掛限價，停損 ${sl:,.2f}！" if passed else "採納惡魔與預言家警告！駁回開單請求，強制空手觀望保本！"
        }
    except Exception as e:
        err_msg = str(e)
        css_txt = (
    "*{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,sans-serif;}"
    "body{background:#05070c;color:#e2e8f0;display:flex;flex-direction:column;align-items:center;padding:4px;}"
    ".arena{position:relative;width:100%;max-width:540px;height:405px;background:radial-gradient(ellipse at 30% 20%,rgba(56,189,248,0.16) 0%,transparent 50%),radial-gradient(ellipse at 75% 80%,rgba(168,85,247,0.15) 0%,transparent 50%),radial-gradient(circle at center,#0d1526 0%,#04060b 85%);border:1px solid #1e293b;border-radius:20px;margin-bottom:12px;overflow:hidden;transition:0.4s;}"
    ".arena.pass{border-color:#00f59b;box-shadow:0 0 28px rgba(0,245,155,0.28);}"
    ".arena.reject{border-color:#f43f5e;box-shadow:0 0 28px rgba(244,63,94,0.25);}"
    ".stars{position:absolute;inset:0;background-image:radial-gradient(1.5px 1.5px at 40px 60px,#fff,transparent),radial-gradient(1px 1px at 140px 30px,#38bdf8,transparent),radial-gradient(1.5px 1.5px at 260px 80px,#fff,transparent),radial-gradient(1px 1px at 380px 45px,#a855f7,transparent),radial-gradient(1.5px 1.5px at 480px 90px,#fff,transparent),radial-gradient(1px 1px at 90px 220px,#fff,transparent),radial-gradient(1.5px 1.5px at 450px 260px,#38bdf8,transparent),radial-gradient(1px 1px at 210px 330px,#fff,transparent),radial-gradient(1.5px 1.5px at 340px 350px,#f59e0b,transparent);opacity:0.75;animation:twinkle 4s ease-in-out infinite alternate;}"
    "@keyframes twinkle{0%{opacity:0.45;}100%{opacity:0.95;}}"
    ".radar{position:absolute;top:50%;left:50%;width:290px;height:290px;margin:-145px 0 0 -145px;border-radius:50%;border:1px dashed rgba(56,189,248,0.25);background:conic-gradient(from 0deg,rgba(56,189,248,0.18) 0deg,transparent 65deg);animation:spin 8s linear infinite;pointer-events:none;}"
    ".gw{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:220px;height:220px;pointer-events:none;opacity:0.55;}"
    ".gs{animation:spin 24s linear infinite;transform-origin:110px 110px;}"
    "@keyframes spin{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}"
    "svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}"
    ".node{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:115px;text-align:center;transition:0.35s;z-index:2;}"
    ".av{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#162033,#090d16);border:2px solid #334155;box-shadow:0 0 14px rgba(0,0,0,0.85);transition:0.35s;padding:6px;}"
    ".av svg{width:100%;height:100%;}"
    ".node.active .av{transform:scale(1.16);box-shadow:0 0 24px var(--c);border-color:var(--c);}"
    ".bg{margin-top:4px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;}"
    ".node.active .bg{background:var(--c);color:#000;}"
    ".st{margin-top:3px;font-size:9.5px;color:#cbd5e1;background:rgba(15,23,42,0.92);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}"
    ".chief{top:50%;left:50%;width:165px;z-index:3;}.chief .av{width:64px;height:64px;border-color:#f59e0b;background:linear-gradient(145deg,#271c08,#0d0f17);padding:7px;}"
    ".n1{top:18%;left:23%;--c:#38bdf8;}.n2{top:18%;left:77%;--c:#a855f7;}"
    ".n5{top:50%;left:13%;--c:#f43f5e;}.n6{top:50%;left:87%;--c:#ec4899;}"
    ".n3{top:82%;left:23%;--c:#10b981;}.n4{top:82%;left:77%;--c:#f59e0b;}"
    ".logs{width:100%;max-width:540px;display:flex;flex-direction:column;gap:8px;}.li{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#131926;border-left:3px solid #475569;}"
    ".vd{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}"
    ".go{display:inline-block;margin-top:8px;padding:6px 14px;border-radius:8px;background:linear-gradient(135deg,#00f59b,#059669);color:#000;font-weight:900;text-decoration:none;font-size:12px;}"
)

bot_svg = {
    "b1": '<svg viewBox="0 0 36 36"><line x1="18" y1="2" x2="18" y2="8" stroke="#38bdf8" stroke-width="2"/><circle cx="18" cy="2" r="2" fill="#38bdf8"/><rect x="6" y="8" width="24" height="20" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="2"/><rect x="10" y="13" width="16" height="7" rx="3" fill="#38bdf8" fill-opacity="0.25" stroke="#38bdf8" stroke-width="1.5"/><circle cx="14" cy="16.5" r="1.8" fill="#38bdf8"/><circle cx="22" cy="16.5" r="1.8" fill="#38bdf8"/><line x1="13" y1="24" x2="23" y2="24" stroke="#38bdf8" stroke-width="1.8" stroke-linecap="round"/></svg>',
    "b2": '<svg viewBox="0 0 36 36"><polygon points="18,3 30,10 30,26 18,33 6,26 6,10" fill="#0f172a" stroke="#a855f7" stroke-width="2"/><path d="M10 18 L14 14 L18 22 L22 12 L26 18" fill="none" stroke="#a855f7" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="18" cy="8" r="1.5" fill="#e879f9"/></svg>',
    "b3": '<svg viewBox="0 0 36 36"><rect x="7" y="7" width="22" height="22" rx="5" fill="#0f172a" stroke="#10b981" stroke-width="2"/><polygon points="18,11 25,18 18,25 11,18" fill="#10b981" fill-opacity="0.3" stroke="#10b981" stroke-width="1.6"/><circle cx="18" cy="18" r="2.2" fill="#6ee7b7"/><line x1="4" y1="14" x2="7" y2="14" stroke="#10b981" stroke-width="2"/><line x1="29" y1="14" x2="32" y2="14" stroke="#10b981" stroke-width="2"/></svg>',
    "b4": '<svg viewBox="0 0 36 36"><path d="M18 4 L30 9 V18 C30 25 24 30 18 33 C12 30 6 25 6 18 V9 Z" fill="#0f172a" stroke="#f59e0b" stroke-width="2"/><rect x="11" y="13" width="14" height="5" rx="2" fill="#f59e0b"/><line x1="18" y1="21" x2="18" y2="27" stroke="#f59e0b" stroke-width="2" stroke-linecap="round"/></svg>',
    "b5": '<svg viewBox="0 0 36 36"><path d="M8 10 L5 3 L13 8 Z M28 10 L31 3 L23 8 Z" fill="#f43f5e"/><rect x="7" y="8" width="22" height="21" rx="6" fill="#0f172a" stroke="#f43f5e" stroke-width="2"/><path d="M11 14 L16 17 L11 18 Z M25 14 L20 17 L25 18 Z" fill="#f43f5e"/><path d="M13 24 Q18 21 23 24" fill="none" stroke="#f43f5e" stroke-width="2" stroke-linecap="round"/></svg>',
    "b6": '<svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="12" fill="#0f172a" stroke="#ec4899" stroke-width="2"/><ellipse cx="18" cy="18" rx="16" ry="5" fill="none" stroke="#f472b6" stroke-width="1.3" transform="rotate(-20 18 18)"/><circle cx="18" cy="18" r="4" fill="#ec4899"/><circle cx="18" cy="18" r="1.5" fill="#fff"/></svg>',
    "bc": '<svg viewBox="0 0 36 36"><path d="M8 11 L11 4 L18 9 L25 4 L28 11 Z" fill="#f59e0b"/><rect x="6" y="11" width="24" height="19" rx="6" fill="#181205" stroke="#f59e0b" stroke-width="2.2"/><rect x="10" y="16" width="16" height="6" rx="2.5" fill="#f59e0b"/><circle cx="14" cy="19" r="1.5" fill="#000"/><circle cx="22" cy="19" r="1.5" fill="#000"/><line x1="14" y1="26" x2="22" y2="26" stroke="#fcd34d" stroke-width="2" stroke-linecap="round"/></svg>'
}
svg_globe = '<div class="stars"></div><div class="radar"></div><svg class="gw" viewBox="0 0 220 220"><circle cx="110" cy="110" r="84" fill="rgba(2,132,199,0.18)" stroke="#38bdf8" stroke-width="1.4"/><g class="gs" stroke="#38bdf8" stroke-width="0.9" fill="none"><ellipse cx="110" cy="110" rx="84" ry="25"/><ellipse cx="110" cy="110" rx="84" ry="54"/><ellipse cx="110" cy="110" rx="25" ry="84"/><ellipse cx="110" cy="110" rx="54" ry="84"/><line x1="26" y1="110" x2="194" y2="110"/><line x1="110" y1="26" x2="110" y2="194"/><circle cx="78" cy="76" r="3" fill="#00f59b"/><circle cx="144" cy="88" r="3" fill="#f59e0b"/><circle cx="132" cy="138" r="3" fill="#38bdf8"/><circle cx="84" cy="135" r="3" fill="#ec4899"/></g></svg>'
svg_lines = '<svg class="lines" viewBox="0 0 540 405"><line id="l1" x1="124" y1="73" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l2" x1="416" y1="73" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l3" x1="124" y1="332" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l4" x1="416" y1="332" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l5" x1="70" y1="202" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><line id="l6" x1="470" y1="202" x2="270" y2="202" stroke="#1e293b" stroke-width="2.5" stroke-dasharray="4"/><circle id="pulse" cx="270" cy="202" r="0" fill="#fff"/></svg>'

nodes_html = (
    f'<div id="n1" class="node n1"><div class="av">{bot_svg["b1"]}</div><div class="bg">01 市場雷達</div><div class="st" id="s1">待命掃描中</div></div>'
    f'<div id="n2" class="node n2"><div class="av">{bot_svg["b2"]}</div><div class="bg">02 量能偵測</div><div class="st" id="s2">等待成交量</div></div>'
    f'<div id="n5" class="node n5"><div class="av">{bot_svg["b5"]}</div><div class="bg">05 唱反調惡魔</div><div class="st" id="s5">準備挑毛病</div></div>'
    f'<div id="n6" class="node n6"><div class="av">{bot_svg["b6"]}</div><div class="bg">06 情緒預言家</div><div class="st" id="s6">感應恐慌貪婪</div></div>'
    f'<div id="n3" class="node n3"><div class="av">{bot_svg["b3"]}</div><div class="bg">03 策略規劃</div><div class="st" id="s3">均線計算中</div></div>'
    f'<div id="n4" class="node n4"><div class="av">{bot_svg["b4"]}</div><div class="bg">04 風控守衛</div><div class="st" id="s4">倉位精算中</div></div>'
    f'<div id="chief" class="node chief" style="--c:#f59e0b;"><div class="av">{bot_svg["bc"]}</div><div class="bg" style="background:#f59e0b;color:#000;">CHIEF 總管決策</div><div class="st" id="sc">點擊上方 BTC 或 ETH</div></div>'
)

js_lines = [
    f"const data = {json.dumps(data_pack, ensure_ascii=False)};",
    f"const err = {json.dumps(err_msg, ensure_ascii=False)};",
    "const sleep = ms => new Promise(r => setTimeout(r, ms));",
    "const logs = document.getElementById('logs');",
    "function beep(f, d, t) { try { const c = new (window.AudioContext || window.webkitAudioContext)(), o = c.createOscillator(), g = c.createGain(); o.type = t || 'sine'; o.frequency.value = f; g.gain.setValueAtTime(0.08, c.currentTime); g.gain.exponentialRampToValueAtTime(0.001, c.currentTime + d); o.connect(g); g.connect(c.destination); o.start(); o.stop(c.currentTime + d); } catch(e) {} }",
    "async function orb(x, y, col) { const p = document.getElementById('pulse'); p.setAttribute('fill', col); p.setAttribute('r', '5'); for (let i = 0; i <= 10; i++) { p.setAttribute('cx', x + (270 - x) * (i / 10)); p.setAttribute('cy', y + (202 - y) * (i / 10)); await sleep(18); } p.setAttribute('r', '0'); }",
    "function log(col, ti, tx, vd, url) { const d = document.createElement('div'); d.className = 'li' + (vd ? ' vd' : ''); if (!vd) d.style.borderLeftColor = col; const b = document.createElement('b'); b.style.color = col; b.textContent = ti + '：'; d.appendChild(b); d.appendChild(document.createTextNode(tx)); if (vd && url) { d.appendChild(document.createElement('br')); const a = document.createElement('a'); a.className = 'go'; a.href = url; a.target = '_blank'; a.textContent = '⚡ 前往 OKX 開單 (' + data.sym + '/USDT)'; d.appendChild(a); } logs.appendChild(d); }",
    "(async () => { if (err) { logs.innerHTML = ''; log('#f43f5e', '⚠️ 查詢失敗', err, false, ''); return; } if (!data) return; logs.innerHTML = ''; document.getElementById('sc').textContent = '圓桌激烈辯論中...';",
    "const debate = [",
    "  ['n1','l1','#38bdf8','s1',data.s1,'[01 市場雷達]',data.l1 + ' 各位，目標已鎖定，請評估！',124,73,440],",
    "  ['n2','l2','#a855f7','s2',data.s2,'[02 量能偵測]','@01 收到！' + data.l2,416,73,500],",
    "  ['n3','l3','#10b981','s3',data.s3,'[03 策略規劃]','@02 依均線結構，' + data.l3 + ' 我建議準備埋伏！',124,332,560],",
    "  ['n5','l5','#f43f5e','s5',data.s5,'[05 唱反調惡魔]','@03 策略規劃 我強烈反對！' + data.l5 + ' 現在進場根本是送頭！',70,202,320],",
    "  ['n6','l6','#ec4899','s6',data.s6,'[06 情緒預言家]','@05 惡魔說得有理，補充全網數據：' + data.l6,470,202,680],",
    "  ['n3','l3','#10b981','s3',data.s3,'[03 策略規劃 (反駁)]','@05 @06 但只要嚴格掛限價不追高、設好停損，盈虧比依然划算！',124,332,580],",
    "  ['n4','l4','#f59e0b','s4',data.s4,'[04 風控守衛 (拍桌)]','都別吵了！規矩我來定：' + data.l4 + ' 誰敢開高倍數我直接否決！',416,332,640]",
    "];",
    "for (const x of debate) { document.getElementById(x.at(0)).classList.add('active'); document.getElementById(x.at(1)).setAttribute('stroke', x.at(2)); document.getElementById(x.at(3)).textContent = x.at(4); beep(x.at(9), 0.1, 'triangle'); log(x.at(2), x.at(5), x.at(6), false, ''); await orb(x.at(7), x.at(8), x.at(2)); await sleep(240); }",
    "document.getElementById('chief').classList.add('active'); document.getElementById('sc').textContent = data.sc; document.getElementById('arena').classList.add(data.passed ? 'pass' : 'reject'); if (data.passed) beep(880, 0.25, 'sine'); else beep(180, 0.35, 'sawtooth'); log('#fcd34d', '[CHIEF 總管最終裁決]', '聽完正反雙方交鋒，我拍板決定：' + data.lc, true, data.passed ? data.okx : ''); })();"
]
css_txt = (
    "*{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,sans-serif;}"
    "body{background:#05070c;color:#e2e8f0;display:flex;flex-direction:column;align-items:center;padding:4px;}"
    ".arena{position:relative;width:100%;max-width:540px;height:405px;background:radial-gradient(ellipse at 30% 20%,rgba(56,189,248,0.16) 0%,transparent 50%),radial-gradient(ellipse at 75% 80%,rgba(168,85,247,0.15) 0%,transparent 50%),radial-gradient(circle at center,#0d1526 0%,#04060b 85%);border:1px solid #1e293b;border-radius:20px;margin-bottom:12px;overflow:hidden;transition:0.4s;}"
    ".arena.pass{border-color:#00f59b;box-shadow:0 0 28px rgba(0,245,155,0.28);}"
    ".arena.reject{border-color:#f43f5e;box-shadow:0 0 28px rgba(244,63,94,0.25);}"
    ".stars{position:absolute;inset:0;background-image:radial-gradient(1.5px 1.5px at 40px 60px,#fff,transparent),radial-gradient(1px 1px at 140px 30px,#38bdf8,transparent),radial-gradient(1.5px 1.5px at 260px 80px,#fff,transparent),radial-gradient(1px 1px at 380px 45px,#a855f7,transparent),radial-gradient(1.5px 1.5px at 480px 90px,#fff,transparent),radial-gradient(1px 1px at 90px 220px,#fff,transparent),radial-gradient(1.5px 1.5px at 450px 260px,#38bdf8,transparent),radial-gradient(1px 1px at 210px 330px,#fff,transparent),radial-gradient(1.5px 1.5px at 340px 350px,#f59e0b,transparent);opacity:0.75;animation:twinkle 4s ease-in-out infinite alternate;}"
    "@keyframes twinkle{0%{opacity:0.45;}100%{opacity:0.95;}}"
    ".radar{position:absolute;top:50%;left:50%;width:290px;height:290px;margin:-145px 0 0 -145px;border-radius:50%;border:1px dashed rgba(56,189,248,0.25);background:conic-gradient(from 0deg,rgba(56,189,248,0.18) 0deg,transparent 65deg);animation:spin 8s linear infinite;pointer-events:none;}"
    ".gw{position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:220px;height:220px;pointer-events:none;opacity:0.55;}"
    ".gs{animation:spin 24s linear infinite;transform-origin:110px 110px;}"
    "@keyframes spin{0%{transform:rotate(0deg);}100%{transform:rotate(360deg);}}"
    "svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}"
    ".node{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:115px;text-align:center;transition:0.35s;z-index:2;}"
    ".av{width:48px;height:48px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#162033,#090d16);border:2px solid #334155;box-shadow:0 0 14px rgba(0,0,0,0.85);transition:0.35s;padding:6px;}"
    ".av svg{width:100%;height:100%;}"
    ".node.active .av{transform:scale(1.16);box-shadow:0 0 24px var(--c);border-color:var(--c);}"
    ".bg{margin-top:4px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;}"
    ".node.active .bg{background:var(--c);color:#000;}"
    ".st{margin-top:3px;font-size:9.5px;color:#cbd5e1;background:rgba(15,23,42,0.92);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}"
    ".chief{top:50%;left:50%;width:160px;z-index:3;}.chief .av{width:64px;height:64px;border-color:#f59e0b;background:linear-gradient(145deg,#271c08,#0d0f17);padding:7px;}"
    ".n1{top:18%;left:23%;--c:#38bdf8;}.n2{top:18%;left:77%;--c:#a855f7;}"
    ".n5{top:50%;left:13%;--c:#f43f5e;}.n6{top:50%;left:87%;--c:#ec4899;}"
    ".n3{top:82%;left:23%;--c:#10b981;}.n4{top:82%;left:77%;--c:#f59e0b;}"
    ".logs{width:100%;max-width:540px;display:flex;flex-direction:column;gap:8px;}.li{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#131926;border-left:3px solid #475569;}"
    ".vd{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}"
    ".go{display:inline-block;margin-top:8px;padding:6px 14px;border-radius:8px;background:linear-gradient(135deg,#00f59b,#059669);color:#000;font-weight:900;text-decoration:none;font-size:12px;}"
)

full_html = (
    '<!DOCTYPE html><html><head><meta charset="UTF-8"><style>' + css_txt + '</style></head><body>'
    '<div id="arena" class="arena">' + svg_globe + svg_lines + nodes_html + '</div>'
    '<div class="logs" id="logs"><div class="li">🌌 宇宙機甲艦橋就緒！設定本金後點擊 ₿ 審核 BTC 或 Ξ 審核 ETH，7 隻專屬向量機甲機器人將環繞旋轉地球與雷達波展開聯合裁決！</div></div>'
    '<script>' + "".join(js_lines) + '<' + '/script></body></html>'
)
components.html(full_html, height=845, scrolling=True)

