import streamlit as st
import urllib.request
import json
import datetime
import time

st.set_page_config(page_title="6-Agent AI 交易圓桌決策台", page_icon="👑", layout="wide")
st.markdown("<style>.block-container{padding:0.8rem;max-width:560px;margin:auto;}footer,#MainMenu{visibility:hidden;}body,.stApp{background:#090b10;color:#e2e8f0;}</style>", unsafe_allow_html=True)

col1, col2 = st.columns([2, 1])
with col1:
    sym = st.text_input("代號", value="BTC", label_visibility="collapsed", placeholder="輸入 BTC / DOGE / SOL").strip().upper() or "BTC"
with col2:
    run = st.button("🚀 啟動 6 AI 會議", use_container_width=True, type="primary")

def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode())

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
        dir_txt = "多頭排列（等回踩 MA10 做多）" if trend == "BULL" else ("空頭排列（等反彈 MA10 做空）" if trend == "BEAR" else "均線糾纏打結觀望")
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
        verdict = f"✅ 核准執行：用 ≤10x 槓桿於 ${entry:.4f} 掛限價單，停損鎖死 ${sl:.4f}！" if passed else "⛔ 駁回開單請求！採納唱反調惡魔警告，強制空手觀望保本。"

        if passed:
            st.success(f"👑 **CHIEF 總管最終裁決**：{verdict}")
        else:
            st.error(f"👑 **CHIEF 總管最終裁決**：{verdict}")
        st.info(f"📡 **01 市場雷達**：鎖定 **{sym}/USDT**，現價 **${px:,.4f}**（短線波段 **{chg:+.2f}%**）")
        st.info(f"🔥 **02 量能偵測**：15分鐘成交量為均量 **{vr:.1f} 倍**（{'🔥 資金明顯爆量表態' if hot else '💤 量能不足防騙線'}）")
        st.info(f"📐 **03 策略規劃**：**{dir_txt}**｜MA5: `${ma5:.4f}` / MA10: `${ma10:.4f}` / MA20: `${ma20:.4f}`")
        st.warning(f"🛡️ **04 風控守衛**：停損距離 **{risk_pct:.2f}%**，強制限制槓桿 **≤ 10x 逐倉**，嚴禁重倉加保證金硬扛")
        st.error(f"😈 **05 唱反調惡魔**：我反對盲目下單！原因：**{'；'.join(objections)}**")

    except Exception as e:
        st.error(f"⚠️ 查詢失敗（請確認合約代號是否正確）：{e}")
