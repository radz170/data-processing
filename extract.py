import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

BASE_SITE = "https://fashion-studio.dicoding.dev"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/110.0.0.0"}

def ambil_konten(url):
    try:
        respon = requests.get(url, headers=HEADERS, timeout=15)
        if respon.status_code == 200:
            return respon.text
    except Exception:
        pass
    return None

def parsing_produk(html_content):
    try:
        soup = BeautifulSoup(html_content, "html.parser")
        kumpulan_data = []
        daftar_kartu = soup.select(".collection-card")
        
        for kartu in daftar_kartu:
            nama = kartu.select_one(".product-title").get_text(strip=True) if kartu.select_one(".product-title") else "N/A"
            harga = kartu.select_one(".price").get_text(strip=True) if kartu.select_one(".price") else "0"
            info_tambahan = [p.get_text(strip=True) for p in kartu.find_all("p")]
            
            item = {
                "title": nama,
                "price": harga,
                "rating": next((s for s in info_tambahan if "Rating:" in s), "Rating: -"),
                "colors": next((s for s in info_tambahan if "Color" in s), "Color: -"),
                "size": next((s for s in info_tambahan if "Size:" in s), "Size: -"),
                "gender": next((s for s in info_tambahan if "Gender:" in s), "Gender: -"),
                "timestamp": pd.Timestamp.now()
            }
            kumpulan_data.append(item)
        return kumpulan_data
    except Exception as e:
        print(f"Gagal parsing produk: {e}")
        return []

def extract_product_data(page_limit=50, pause_time=1.0):
    try:
        hasil_akhir = []
        print(f"--- Memulai pengambilan data dari {BASE_SITE} ---")
        
        for paku in range(1, page_limit + 1):
            target = f"{BASE_SITE}/" if paku == 1 else f"{BASE_SITE}/page{paku}"
            print(f"Mengambil halaman {paku}...")
            html_mentah = ambil_konten(target)
            
            if not html_mentah: break
            data_halaman = parsing_produk(html_mentah)
            if not data_halaman: break
                
            hasil_akhir.extend(data_halaman)
            time.sleep(pause_time)
        
        df_produk = pd.DataFrame(hasil_akhir)
        print(f"Total data diekstrak: {len(df_produk)} baris.")
        return df_produk
    except Exception as e:
        print(f"Terjadi kesalahan sistem saat ekstraksi: {e}")
        return pd.DataFrame()