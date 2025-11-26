import yfinance as yf
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

# --- KONFIGURASI ---
# Masukkan maksimal 4 kode saham yang ingin dipantau sekaligus.
# Anda bisa menggantinya, misal: 'GOTO.JK', 'UNVR.JK', dll.
DAFTAR_SAHAM = ["BBCA.JK", "BUMI.JK", "TLKM.JK", "ANTM.JK"]

def dashboard_saham():
    print(f"\n[{datetime.now()}] MEMULAI ANALISIS DASHBOARD MARKET...")
    print("=" * 60)

    # 1. SIAPKAN KANVAS (GRID 2x2)
    # Kita membuat frame besar dengan 2 baris dan 2 kolom
    # figsize=(15, 10) artinya ukuran jendela lebar 15 inci, tinggi 10 inci
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    
    # Beri Judul Besar di paling atas
    fig.suptitle(f'Market Dashboard: Monitoring {len(DAFTAR_SAHAM)} Saham Pilihan', fontsize=16, fontweight='bold')

    # Ratakan array axis agar mudah di-looping (dari matriks 2x2 jadi list memanjang 1-4)
    axs_flat = axs.flatten()

    # 2. LOOPING (MENGULANG PROSES UNTUK SETIAP SAHAM)
    for i, symbol in enumerate(DAFTAR_SAHAM):
        ax = axs_flat[i] # Pilih kotak grafik yang aktif (Kotak 1, 2, 3, atau 4)
        print(f"⏳ [{i+1}/4] Sedang menarik data {symbol}...")

        try:
            # Ambil data 2 tahun terakhir
            df = yf.download(symbol, period="2y", interval="1d", progress=False)
            
            if len(df) > 0:
                # Ambil kolom Close dan pastikan formatnya benar
                harga = df['Close']
                
                # Hitung Indikator (SMA 50 & SMA 200)
                sma_50 = harga.rolling(window=50).mean()   # Garis Oranye
                sma_200 = harga.rolling(window=200).mean() # Garis Merah

                # --- MENGGAMBAR DI KOTAK KECIL ---
                # 1. Gambar Harga (Biru)
                ax.plot(df.index, harga, label='Harga', color='blue', linewidth=1, alpha=0.6)
                # 2. Gambar SMA 50 (Oranye)
                ax.plot(df.index, sma_50, label='SMA 50', color='orange', linewidth=1.5)
                # 3. Gambar SMA 200 (Merah)
                ax.plot(df.index, sma_200, label='SMA 200', color='red', linewidth=2)

                # --- LOGIKA STATUS (JUDUL GRAFIK) ---
                # Kita ambil nilai terakhir untuk menentukan warna judul
                last_sma50 = sma_50.iloc[-1]
                last_sma200 = sma_200.iloc[-1]
                
                # Konversi ke angka biasa (float) untuk mencegah error tipe data
                if isinstance(last_sma50, pd.Series): last_sma50 = last_sma50.item()
                if isinstance(last_sma200, pd.Series): last_sma200 = last_sma200.item()

                # Tentukan status Tren
                if last_sma50 > last_sma200:
                    status = "UPTREND (Bullish) 🚀"
                    warna_judul = "green" # Judul Hijau jika bagus
                else:
                    status = "DOWNTREND (Bearish) 🔻"
                    warna_judul = "red"   # Judul Merah jika jelek

                # Set Judul per Kotak
                ax.set_title(f"{symbol} - {status}", color=warna_judul, fontweight='bold')
                
                # Percantik Tampilan
                ax.grid(True, linestyle='--', alpha=0.5) # Garis kotak-kotak tipis
                ax.legend(fontsize='small') # Keterangan garis

            else:
                ax.set_title(f"{symbol} - Gagal Ambil Data")

        except Exception as e:
            print(f"❌ Error pada {symbol}: {e}")
            ax.set_title(f"{symbol} - Error")

    # 3. TAMPILKAN HASIL AKHIR
    print("\n✅ Selesai! Menampilkan jendela grafik Dashboard...")
    print("=" * 60)
    
    # Agar grafik rapi dan tidak saling tumpang tindih teksnya
    plt.tight_layout() 
    
    # Tampilkan jendela (Program akan berhenti di sini sampai jendela ditutup)
    plt.show()

if __name__ == "__main__":
    dashboard_saham()