import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="6-Agent AI 交易圓桌決策台", page_icon="👑", layout="wide")
st.markdown("<style>.block-container{padding:0.5rem;max-width:100%;}footer,#MainMenu{visibility:hidden;}body,.stApp{background:#090b10;}</style>", unsafe_allow_html=True)

html_code = r"""<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
  *{box-sizing:border-box;margin:0;padding:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;}
  body{background:#090b10;color:#e2e8f0;min-height:100vh;display:flex;flex-direction:column;align-items:center;padding:12px;}
  .header{width:100%;max-width:540px;display:flex;gap:8px;margin-bottom:14px;}
  input{flex:1;background:#131722;border:1px solid #2a3244;color:#fff;padding:12px 14px;border-radius:10px;font-size:15px;font-weight:bold;text-transform:uppercase;outline:none;}
  input:focus{border-color:#f59e0b;}
  button{background:linear-gradient(135deg,#f59e0b,#d97706);color:#000;border:none;padding:12px 18px;border-radius:10px;font-weight:900;font-size:14px;cursor:pointer;}
  .arena{position:relative;width:100%;max-width:540px;height:350px;background:radial-gradient(circle at center,#141a29 0%,#090b10 75%);border:1px solid #1e293b;border-radius:18px;margin-bottom:14px;overflow:hidden;}
  svg.lines{position:absolute;inset:0;width:100%;height:100%;pointer-events:none;}
  .node{position:absolute;transform:translate(-50%,-50%);display:flex;flex-direction:column;align-items:center;width:110px;text-align:center;transition:0.3s;}
  .avatar{width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:20px;background:#131722;border:2px solid #334155;transition:0.3s;}
  .node.active .avatar{transform:scale(1.15);box-shadow:0 0 20px var(--c);border-color:var(--c);}
  .badge{margin-top:5px;padding:2px 7px;border-radius:6px;font-size:10px;font-weight:900;background:#1e293b;color:#94a3b8;}
  .node.active .badge{background:var(--c);color:#000;}
  .stat{margin-top:3px;font-size:10px;color:#cbd5e1;background:rgba(15,23,42,0.85);padding:2px 6px;border-radius:4px;border:1px solid #1e293b;white-space:nowrap;}
  .chief{top:50%;left:50%;width:155px;}
  .chief .avatar{width:62px;height:62px;font-size:28px;border-color:#f59e0b;}
  .n1{top:18%;left:22%;--c:#38bdf8;}
  .n2{top:18%;left:78%;--c:#a855f7;}
  .n3{top:80%;left:20%;--c:#10b981;}
  .n4{top:80%;left:80%;--c:#f59e0b;}
  .n5{top:50%;left:14%;--c:#f43f5e;}
  .log-box{width:100%;max-width:540px;background:#111520;border:1px solid #1e293b;border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:8px;}
  .log-item{font-size:12.5px;line-height:1.5;padding:9px 11px;border-radius:8px;background:#181e2c;border-left:3px solid #475569;}
  .verdict{background:rgba(245,158,11,0.14);border:1px solid #f59e0b;border-left:4px solid #f59e0b;font-weight:bold;color:#fef3c7;}
</style>
</head>
<body>
  <div class="header">
    <input id="sym" value="BTC" placeholder="輸入代號如 BTC / DOGE / SNDK">
    <button onclick="runCouncil()">🚀 啟動 6 AI 會議</button>
  </div>
  <div class="arena">
    <svg class="lines" viewBox="0 0 540 350">
      <line id="l1" x1="118" y1="63" x2="270" y2="175" stroke="#1e293b" stroke-width="2" stroke-dasharray="4"/>
      <line id="l2" x1="421" y1="63" x2="270" y2="175" stroke="#1e293b" stroke-width="2" stroke-dasharray="4"/>
      <line id="l3" x1="108" y1="280" x2="270" y2="175" stroke="#1e293b" stroke-width="2" stroke-dasharray="4"/>
      <line id="l4" x1="432" y1="280" x2="270" y2="175" stroke="#1e293b" stroke-width="2" stroke-dasharray="4"/>
      <line id="l5" x1="75" y1="175" x2="270" y2="175" stroke="#1e293b" stroke-width="2" stroke-dasharray="4"/>
    </svg>
    <div id="n1" class="node n1"><div class="avatar">📡</div><div class="badge">01 市場雷達</div><div class="stat" id="s1">待命掃描中</div></div>
    <div id="n2" class="node n2"><div class="avatar">🔥</div><div class="badge">02 量能偵測</div><div class="stat" id="s2">等待成交量</div></div>
    <div id="n5" class="node n5"><div class="avatar">😈</div><div class="badge">05 唱反調惡魔</div><div class="stat" id="s5">準備挑毛病</div></div>
    <div id="n3" class="node n3"><div class="avatar">📐</div><div class="badge">03 策略規劃</div><div class="stat" id="s3">均線計算中</div></div>
    <div id="n4" class="node n4"><div class="avatar">🛡️</div><div class="badge">04 風控守衛</div><div class="stat" id="s4">鎖定 ≤10x</div></div>
    <div id="chief" class="node chief" style="--c:#f59e0b;"><div class="avatar">👑</div><div class="badge" style="background:#f59e0b;color:#000;">CHIEF 總管決策</div><div class="stat" id="sc">輸入幣種啟動審核</div></div>
  </div>
  <div class="log-box" id="logs">
    <div class="log-item">💡 輸入代號（如 <b>BTC</b>、<b>DOGE</b>、<b>SNDK</b>、<b>XAU</b>），按「啟動 6 AI 會議」開始連線辯論。</div>
  </div>
<script>
const sleep = ms => new Promise(r => setTimeout(r, ms));
const fmt = n => n >= 100 ? n.toFixed(2) : (n >= 1 ? n.toFixed(4) : n.toFixed(5));
const API = 'https://' + 'https://okx.com';

async function runCouncil() {
  const s = document.getElementById('sym').value.trim().toUpperCase() || 'BTC';
  const logs = document.getElementById('logs');
  logs.innerHTML = '';
  ['n1','n2','n3','n4','n5','chief'].forEach(id => document.getElementById(id).classList.remove('active'));
  ['l1','l2','l3','l4','l5'].forEach(id => document.getElementById(id).setAttribute('stroke','#1e293b'));
  document.getElementById('sc').innerText = '召集會議中...';

  const addLog = (color, title, text, isVerdict=false) => {
    const d = document.createElement('div');
    d.className = 'log-item' + (isVerdict ? ' verdict' : '');
    if(!isVerdict) d.style.borderLeftColor = color;
    d.innerHTML = '<b style="color:' + color + '">' + title + '：</b>' + text;
    logs.appendChild(d);
  };

  try {
    document.getElementById('n1').classList.add('active');
    document.getElementById('l1').setAttribute('stroke','#38bdf8');
    const tkRes = await fetch(API + 'ticker?instId=' + s + '-USDT-SWAP').then(r=>r.json());
    const tk = tkRes.data && tkRes.data[0];
    if(!tk) { addLog('#f43f5e','系統錯誤','OKX 找不到 ' + s + '-USDT-SWAP 合約'); return; }
    const px = parseFloat(tk.last), o24 = parseFloat(tk.open24h), chg = ((px-o24)/o24*100);
    document.getElementById('s1').innerText = '$' + fmt(px) + ' (' + (chg>=0?'+':'') + chg.toFixed(2) + '%)';
    addLog('#38bdf8','📡 01 市場雷達','鎖定 <b>' + s + '/USDT</b>，現價 <b>$' + fmt(px) + '</b>，24H 漲跌 <b>' + chg.toFixed(2) + '%</b>。');
    await sleep(500);

    document.getElementById('n2').classList.add('active');
    document.getElementById('l2').setAttribute('stroke','#a855f7');
    const kRes = await fetch(API + 'candles?instId=' + s + '-USDT-SWAP&bar=15m&limit=22').then(r=>r.json());
    const arr = kRes.data;
    const cls = arr.map(k=>parseFloat(k[4])), vols = arr.map(k=>parseFloat(k[5]));
    const avgV = vols.slice(1,11).reduce((a,b)=>a+b,0)/10, curV = Math.max(vols[0],vols[1]), vr = avgV>0?(curV/avgV):1;
    const hot = vr >= 1.8;
    document.getElementById('s2').innerText = '15m量 ' + vr.toFixed(1) + 'x ' + (hot?'🔥爆量':'💤縮量');
    addLog('#a855f7','🔥 02 量能偵測','15分鐘成交量為均量 <b>' + vr.toFixed(1) + ' 倍</b>（' + (hot?'資金明顯表態進場':'量能不足，小心假突破騙線') + '）。');
    await sleep(500);

    document.getElementById('n3').classList.add('active');
    document.getElementById('l3').setAttribute('stroke','#10b981');
    const ma5 = cls.slice(0,5).reduce((a,b)=>a+b,0)/5, ma10 = cls.slice(0,10).reduce((a,b)=>a+b,0)/10, ma20 = cls.slice(0,20).reduce((a,b)=>a+b,0)/20;
    const trend = (ma5>ma10 && ma10>ma20) ? 'BULL' : ((ma5<ma10 && ma10<ma20) ? 'BEAR' : 'FLAT');
    const dirTxt = trend==='BULL'?'多頭排列(回踩MA10多)':(trend==='BEAR'?'空頭排列(反彈MA10空)':'均線糾纏打結');
    const entry = trend==='BULL'?ma10:(trend==='BEAR'?ma10:px);
    const sl = trend==='BULL'?ma20*0.992:(trend==='BEAR'?ma20*1.008:px*0.985);
    document.getElementById('s3').innerText = dirTxt;
    addLog('#10b981','📐 03 策略規劃','均線判讀：<b>' + dirTxt + '</b>。建議掛限價 <b>$' + fmt(entry) + '</b>，停損設 <b>$' + fmt(sl) + '</b>（絕不市價追單）。');
    await sleep(500);

    document.getElementById('n4').classList.add('active');
    document.getElementById('l4').setAttribute('stroke','#f59e0b');
    const riskPct = Math.abs((entry - sl)/entry * 100);
    document.getElementById('s4').innerText = '停損距 ' + riskPct.toFixed(2) + '%';
    addLog('#f59e0b','🛡️ 04 風控守衛','停損距離為 <b>' + riskPct.toFixed(2) + '%</b>。強制限制槓桿 <b>≤ 10x 逐倉</b>，嚴禁開啟 50x/75x 賭命倍數，虧損達標即離場不加保證金。');
    await sleep(500);

    document.getElementById('n5').classList.add('active');
    document.getElementById('l5').setAttribute('stroke','#f43f5e');
    const day = new Date().getDay(), hr = new Date().getHours();
    let objections = [];
    if(day===0 || day===6) objections.push('今天是週末無量震盪盤，手動開單極易被雙向掃停損');
    if(!hot) objections.push('15m 成交量僅 ' + vr.toFixed(1) + ' 倍（縮量），極可能是主力畫的假 K 線陷阱');
    if(trend==='FLAT') objections.push('MA5/10/20 三線打結無方向，此時進場跟猜硬幣沒兩樣');
    if(Math.abs(chg)>12) objections.push('24H 已劇烈波動 ' + chg.toFixed(1) + '%，情緒過熱隨時可能反向插針洗盤');
    if(hr>=22 || hr<=3) objections.push('目前為美股開盤或深夜劇烈掃盤時段，插針風險極高');
    if(objections.length===0) objections.push('即便順勢爆量，仍須防範整點換線（52分~03分）瞬間插針');
    document.getElementById('s5').innerText = '提出 ' + objections.length + ' 項反對';
    addLog('#f43f5e','😈 05 唱反調惡魔','我反對盲目下單！原因：<b>' + objections.join('；') + '</b>。');
    await sleep(600);

    document.getElementById('chief').classList.add('active');
    const pass = (trend !== 'FLAT') && hot && (day !== 0 && day !== 6);
    document.getElementById('sc').innerText = pass ? '✅ 核准限價埋伏' : '⛔ 駁回！空手觀望';
    addLog('#fcd34d','👑 CHIEF 總管最終裁決', pass
      ? '正反意見辯論完畢：<b>' + s + '/USDT</b> 符合「順勢均線＋1.8倍以上真爆量」。<b>核准執行</b>：請用 ≤10x 槓桿於 <b>$' + fmt(entry) + '</b> 掛限價單，停損鎖死 <b>$' + fmt(sl) + '</b>！'
      : '採納 05 唱反調惡魔警告！目前 <b>' + s + '/USDT</b> 欠缺「平日順勢＋爆量確認」條件，<b>駁回開單請求，強制空手觀望保本</b>！', true);
  } catch(e) {
    addLog('#f43f5e','連線異常','無法連線至 OKX API，請確認網路狀態後重試。');
  }
}
</script>
</body>
</html>
"""

components.html(html_code, height=820, scrolling=True)
