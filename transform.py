import pandas as pd
import re

KURS_USD_KE_IDR = 16000.0

def bersihkan_harga(teks_harga):
    if not isinstance(teks_harga, str):
        return None
    try:
        angka_mentah = re.sub(r'[^\d.]', '', teks_harga)
        return float(angka_mentah) * KURS_USD_KE_IDR
    except:
        return None

def ambil_angka_rating(teks_rating):
    try:
        if not teks_rating:
            return None
        pola = re.findall(r"\d+\.\d+|\d+", str(teks_rating))
        return float(pola[0]) if pola else None
    except Exception as e:
        print(f"Gagal ambil rating: {e}")
        return None

def transform_product_data(df_mentah):
    try:
        if df_mentah is None or df_mentah.empty:
            return pd.DataFrame()

        df = df_mentah.copy()
        print("--- Memulai Transformasi Data ---")

        df.columns = df.columns.str.lower()

        # 1. Filter produk invalid
        df = df[~df["title"].astype(str).str.contains(r"unknown|unnamed|n/a", case=False, na=False)]

        # 2. Transform dulu
        df["price"] = df["price"].apply(bersihkan_harga)
        df["rating"] = df["rating"].apply(ambil_angka_rating)

        df["colors"] = df["colors"].apply(
            lambda x: int(re.search(r"\d+", str(x)).group()) if re.search(r"\d+", str(x)) else 0
        )

        df["size"] = df["size"].apply(
            lambda x: str(x).replace("Size:", "").strip() if isinstance(x, str) else ""
        )

        df["gender"] = df["gender"].apply(
            lambda x: str(x).replace("Gender:", "").strip() if isinstance(x, str) else ""
        )

        # 3. Hapus yang invalid
        df = df.dropna(subset=["price", "rating"])

        # 4. Hapus duplikat
        df = df.drop_duplicates(subset=["title", "price", "size", "gender"], keep="first")

        print(f"Transformasi selesai. Data bersih: {len(df)} baris.")
        return df
    except Exception as e:
        print(f"Terjadi kesalahan saat transformasi: {e}")
        return pd.DataFrame()