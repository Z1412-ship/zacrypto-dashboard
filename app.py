import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Zacrypto Super App", layout="wide", page_icon="💎")

# --- INISIALISASI SESSION STATE (DOMPET VIRTUAL) ---
if 'portfolio' not in st.session_state:
    st.session_state['portfolio'] = {} # Format: {'BBCA': {'qty': 10, 'avg_price': 9000}}

if 'saldo_idr' not in st.session_state:
    st.session_state['saldo_idr'] = 100000000 # Modal 100 Juta Rupiah

if 'saldo_usd' not in st.session_state:
    st.session_state['saldo_usd'] = 10000 # Modal 10 Ribu Dollar

# =========================================
# CSS STYLE
# =========================================
st.markdown(
    """
    <style>
    /* Logo Header */
    header[data-testid="stHeader"]::after {
        content: 'Zacrypto Super App';
        position: absolute;
        top: 18px; left: 20px;
        font-size: 24px; font-weight: 900;
        color: #ffffff; font-family: sans-serif; z-index: 9999;
    }
    button[data-testid="baseButton-header"] { display: none; }
    
    /* Styling Robot & Wallet */
    .robot-box {
        background-color: #151920; border: 1px solid #303030;
        padding: 20px; border-radius: 10px; margin-bottom: 20px;
    }
    .wallet-box {
        background-color: #0e1117; border: 1px solid #2ecc71;
        padding: 15px; border-radius: 10px; margin-bottom: 20px; text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# =========================================
# DATASET
# =========================================
LIST_CRYPTO = {
    "BTC (Bitcoin)": "BTC-USD", "ETH (Ethereum)": "ETH-USD", "SOL (Solana)": "SOL-USD",
    "BNB (Binance Coin)": "BNB-USD", "XRP (Ripple)": "XRP-USD", "DOGE (Dogecoin)": "DOGE-USD",
    "ADA (Cardano)": "ADA-USD", "SHIB (Shiba Inu)": "SHIB-USD", "AVAX (Avalanche)": "AVAX-USD",
    "PEPE (Pepe Coin)": "PEPE-USD"
}

LIST_SAHAM = {
    "BBCA (BCA)": "BBCA.JK", "BBRI (BRI)": "BBRI.JK", "BMRI (Mandiri)": "BMRI.JK",
    "GOTO (GoTo)": "GOTO.JK", "ANTM (Aneka Tambang)": "ANTM.JK", "TLKM (Telkom)": "TLKM.JK",
    "ASII (Astra)": "ASII.JK", "UNTR (United Tractors)": "UNTR.JK", "ICBP (Indofood)": "ICBP.JK",
    "BUMI (Bumi Resources)": "BUMI.JK"
}

# =========================================
# OTAK ROBOT & FUNGSI BANTU
# =========================================
def analisis_teknikal_komplit(df):
    if len(df) < 50: return None
    close = df['Close']
    if isinstance(close, pd.DataFrame): close = close.iloc[:, 0]
    
    ema_50 = close.ewm(span=50).mean()
    ema_200 = close.ewm(span=200).mean()
    
    delta = close.diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    last_close = close.iloc[-1]
    last_ema50 = ema_50.iloc[-1]
    last_rsi = rsi.iloc[-1]
    
    skor = 0
    positif, negatif = [], []
    
    if last_close > last_ema50: skor += 20; positif.append("Tren NAIK")
    else: negatif.append("Tren TURUN")
    
    if last_ema50 > ema_200.iloc[-1]: skor += 20; positif.append("Golden Cross")
    
    if last_rsi < 30: skor += 30; positif.append("Oversold (Murah)")
    elif last_rsi > 70: skor -= 20; negatif.append("Overbought (Mahal)")
    
    rekomendasi = "NETRAL"
    warna = "#F1C40F"
    if skor >= 60: rekomendasi = "STRONG BUY 🚀"; warna = "#2ECC71"
    elif skor >= 40: rekomendasi = "ACCUMULATE ✅"; warna = "#3498DB"
    elif skor <= 20: rekomendasi = "STRONG SELL ❌"; warna = "#E74C3C"
    
    return {"skor": skor, "rekomendasi": rekomendasi, "warna": warna, "positif": positif, "negatif": negatif, "rsi": last_rsi}

def hitung_seasonality(df):
    try:
        df.index = pd.to_datetime(df.index)
        close = df['Close']
        if isinstance(close, pd.DataFrame): close = close.iloc[:, 0]
        m_ret = close.resample('ME').last().pct_change() * 100
        season = pd.DataFrame({'Thn': m_ret.index.year, 'Bln': m_ret.index.month, 'Ret': m_ret.values.flatten()})
        piv = season.pivot(index='Thn', columns='Bln', values='Ret').sort_index(ascending=False)
        piv.columns = [{1:'Jan',2:'Feb',3:'Mar',4:'Apr',5:'Mei',6:'Jun',7:'Jul',8:'Ags',9:'Sep',10:'Okt',11:'Nov',12:'Des'}.get(c, c) for c in piv.columns]
        return piv
    except: return pd.DataFrame()

def format_rupiah(angka):
    return f"Rp {angka:,.0f}".replace(",", ".")

def style_profit_loss(val):
    color = '#2ecc71' if val > 0 else '#e74c3c' if val < 0 else 'white'
    return f'color: {color}; font-weight: bold;'

# =========================================
# UI UTAMA
# =========================================
st.write("")
st.write("") 

# --- SIDEBAR BARU: INFO DOMPET ---
with st.sidebar:
    st.markdown("### 💼 Dompet Saya")
    st.markdown(f"""
    <div class="wallet-box">
        <p style="margin:0; color:#bdc3c7; font-size:12px;">Saldo Rupiah (Saham)</p>
        <h3 style="margin:0; color:#00C805;">{format_rupiah(st.session_state['saldo_idr'])}</h3>
        <hr style="border-color:#303030;">
        <p style="margin:0; color:#bdc3c7; font-size:12px;">Saldo Dollar (Crypto)</p>
        <h3 style="margin:0; color:#F7931A;">$ {st.session_state['saldo_usd']:,.2f}</h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.info("💡 **Tips:** Refresh halaman akan mereset saldo kembali ke awal (karena ini mode simulasi tanpa database).")

# --- AREA CARI ---
c_jenis, c_cari = st.columns([1, 2])
with c_jenis:
    pasar = st.radio("Pilih Pasar:", ["🇮🇩 Saham Indonesia", "🌍 Crypto Global"], horizontal=True)

if "Crypto" in pasar:
    curr_list = LIST_CRYPTO; curr_sym = "$"; is_crypto = True
else:
    curr_list = LIST_SAHAM; curr_sym = "Rp"; is_crypto = False

with c_cari:
    pilihan_label = st.selectbox(f"🔍 Cari Aset:", list(curr_list.keys()))

symbol = curr_list[pilihan_label]
ticker = pilihan_label.split(" ")[0]

# --- PROSES DATA ---
with st.spinner(f'Menganalisis {ticker}...'):
    try:
        df = yf.download(symbol, period="max", interval="1d", progress=False)
        
        if len(df) > 50:
            close = df['Close']
            if isinstance(close, pd.DataFrame): close = close.iloc[:, 0]
            
            # Data Harga
            last_price = close.iloc[-1]
            prev_price = close.iloc[-2]
            change = ((last_price - prev_price) / prev_price) * 100
            
            # Format Harga
            if is_crypto: str_price = f"${last_price:,.4f}"
            else: str_price = format_rupiah(last_price)

            # Robot
            robot = analisis_teknikal_komplit(df)

            # --- HEADER ---
            c1, c2 = st.columns([1, 2])
            with c1:
                st.metric(f"Harga {ticker}", str_price, f"{change:.2f}%", delta_color="normal" if change>=0 else "inverse")
            with c2:
                st.markdown(f"""
                <div class="robot-box" style="padding: 10px 20px;">
                    <h4 style="margin:0; color:#bdc3c7;">🤖 Keputusan AI: <span style="color:{robot['warna']}">{robot['rekomendasi']}</span></h4>
                </div>""", unsafe_allow_html=True)

            # --- TAB MENU ---
            tabs = st.tabs(["⚡ Simulator Trading", "🧠 Analisis Robot", "📊 Grafik", "📅 Seasonality", "🎒 Portfolio Saya"])

            # === TAB 1: SIMULATOR TRADING ===
            with tabs[0]:
                st.subheader(f"Transaksi {ticker}")
                
                # Input Jumlah
                if is_crypto:
                    qty = st.number_input("Jumlah Koin (Unit):", min_value=0.0000, value=0.1, step=0.0001, format="%.4f")
                else:
                    lot = st.number_input("Jumlah Lot (1 Lot = 100 lembar):", min_value=1, value=1, step=1)
                    qty = lot * 100 # Konversi ke lembar
                
                # Hitung Total
                total_val = qty * last_price
                if is_crypto: str_total = f"$ {total_val:,.2f}"
                else: str_total = format_rupiah(total_val)
                
                st.write(f"💰 **Total Nilai:** {str_total}")

                # Tombol Beli & Jual
                cb1, cb2 = st.columns(2)
                
                # LOGIKA BELI
                with cb1:
                    if st.button(f"BELI {ticker}", use_container_width=True, type="primary"):
                        sukses = False
                        if is_crypto:
                            if st.session_state['saldo_usd'] >= total_val:
                                st.session_state['saldo_usd'] -= total_val
                                sukses = True
                        else:
                            if st.session_state['saldo_idr'] >= total_val:
                                st.session_state['saldo_idr'] -= total_val
                                sukses = True
                        
                        if sukses:
                            # Update Portfolio
                            if ticker not in st.session_state['portfolio']:
                                st.session_state['portfolio'][ticker] = {'qty': 0, 'total_cost': 0, 'type': 'Crypto' if is_crypto else 'Saham'}
                            
                            # Average Down Logic
                            old_qty = st.session_state['portfolio'][ticker]['qty']
                            old_cost = st.session_state['portfolio'][ticker]['total_cost']
                            st.session_state['portfolio'][ticker]['qty'] += qty
                            st.session_state['portfolio'][ticker]['total_cost'] += total_val
                            
                            st.success(f"Berhasil membeli {qty} {ticker}!")
                            st.rerun()
                        else:
                            st.error("Saldo tidak cukup!")

                # LOGIKA JUAL
                with cb2:
                    if st.button(f"JUAL {ticker}", use_container_width=True):
                        if ticker in st.session_state['portfolio'] and st.session_state['portfolio'][ticker]['qty'] >= qty:
                            # Tambah Saldo
                            if is_crypto: st.session_state['saldo_usd'] += total_val
                            else: st.session_state['saldo_idr'] += total_val
                            
                            # Kurangi Barang
                            st.session_state['portfolio'][ticker]['qty'] -= qty
                            st.session_state['portfolio'][ticker]['total_cost'] -= (qty * (st.session_state['portfolio'][ticker]['total_cost'] / (st.session_state['portfolio'][ticker]['qty'] + qty))) # Kurangi cost proporsional
                            
                            # Hapus jika habis
                            if st.session_state['portfolio'][ticker]['qty'] <= 0.000001:
                                del st.session_state['portfolio'][ticker]
                                
                            st.success(f"Berhasil menjual {qty} {ticker}!")
                            st.rerun()
                        else:
                            st.error("Barang tidak cukup untuk dijual!")

            # === TAB 2: ROBOT ===
            with tabs[1]:
                c_a, c_b = st.columns(2)
                with c_a: st.success(f"✅ POSITIF: {', '.join(robot['positif']) if robot['positif'] else '-'}")
                with c_b: st.error(f"❌ NEGATIF: {', '.join(robot['negatif']) if robot['negatif'] else '-'}")
                st.metric("RSI Score", f"{robot['rsi']:.1f}")

            # === TAB 3: GRAFIK ===
            with tabs[2]:
                fig, ax = plt.subplots(figsize=(12, 5))
                ax.plot(df.index, close, color=('#F7931A' if is_crypto else '#00C805'))
                ax.plot(df.index, df['Close'].ewm(span=50).mean(), color='white', linestyle='--', alpha=0.5)
                ax.set_title(f"Chart {ticker}"); ax.grid(True, alpha=0.1)
                ax.patch.set_alpha(0); fig.patch.set_alpha(0)
                ax.tick_params(colors='white'); ax.spines['bottom'].set_color('white'); ax.spines['left'].set_color('white')
                st.pyplot(fig)

            # === TAB 4: SEASONALITY ===
            with tabs[3]:
                st.dataframe(hitung_seasonality(df).style.map(style_profit_loss).format("{:.2f}%"), use_container_width=True)

            # === TAB 5: PORTFOLIO ===
            with tabs[4]:
                st.subheader("🎒 Aset Saya")
                if len(st.session_state['portfolio']) > 0:
                    data_port = []
                    for t, data in st.session_state['portfolio'].items():
                        # Hitung Estimasi Nilai Sekarang (Perlu harga realtime, kita pakai last_price jika simbol sama)
                        # *Catatan: Di real app, harus fetch harga semua aset. Di sini kita simplifikasi.*
                        est_price = last_price if t == ticker else 0 # Hanya update harga jika aset yang dibuka sama
                        
                        avg_price = data['total_cost'] / data['qty'] if data['qty'] > 0 else 0
                        
                        data_port.append({
                            "Aset": t,
                            "Jenis": data['type'],
                            "Jumlah": f"{data['qty']:.4f}",
                            "Avg Price": f"{avg_price:,.0f}",
                            "Total Modal": f"{data['total_cost']:,.0f}"
                        })
                    
                    st.table(pd.DataFrame(data_port))
                    st.caption("*Catatan: Nilai portfolio diupdate real-time saat kamu membuka halaman aset tersebut.")
                else:
                    st.info("Belum ada aset. Yuk beli di Tab Simulator!")

    except Exception as e: st.error(f"Error: {e}")