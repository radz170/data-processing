from utils.extract import extract_product_data
from utils.transform import transform_product_data
from utils.load import eksekusi_penyimpanan
import pandas as pd

def cek_kualitas_data(df):
    print("\n" + "="*50)
    print("RINGKASAN INFORMASI DATASET")
    print("="*50)

    # Menampilkan info struktur data
    print("\n[INFO STRUKTUR DATA]")
    df.info() 

    print("\n" + "="*50)
    print("VALIDASI KUALITAS DATA")
    print("="*50)

    # 1. Cek Nilai Null
    null_counts = df.isnull().sum()
    total_null = null_counts.sum()
    if total_null == 0:
        print("- Status Nilai Null: BERSIH (Tidak ada nilai kosong)")
    else:
        print(f"- Status Nilai Null: PERINGATAN (Ditemukan {total_null} nilai kosong!)")
        print(null_counts[null_counts > 0])

    # 2. Cek Duplikat
    duplicate_count = df.duplicated().sum()
    if duplicate_count == 0:
        print("- Status Duplikat: BERSIH (Tidak ada data redundan)")
    else:
        print(f"- Status Duplikat: PERINGATAN (Ditemukan {duplicate_count} data duplikat!)")

    # 3. Cek Nilai Invalid
    # Pengecekan Title
    invalid_title = 0
    if 'title' in df.columns:
        invalid_title = df['title'].str.contains("Unknown Product", case=False).sum()
        if invalid_title == 0:
            print("- Status Title : BERSIH (Tidak ada 'Unknown Product')")
        else:
            print(f"- Status Title : PERINGATAN (Ditemukan {invalid_title} data 'Unknown')")

    # Pengecekan Price
    invalid_price = 0
    if 'price' in df.columns:
        invalid_price = df['price'].isnull().sum() + (df['price'] <= 0).sum()
        if invalid_price == 0:
            print("- Status Harga : BERSIH (Tidak ada 'Price Unavailable' atau <= 0)")
        else:
            print(f"- Status Harga : PERINGATAN (Ditemukan {invalid_price} data tidak valid)")

    # Pengecekan Rating
    invalid_rating = 0
    if 'rating' in df.columns:
        invalid_rating = df['rating'].isnull().sum()
        if invalid_rating == 0:
            print("- Status Rating: BERSIH (Tidak ada 'Not Rated' atau 'Invalid Rating')")
        else:
            print(f"- Status Rating: PERINGATAN (Ditemukan {invalid_rating} data tidak valid)")

    print("-" * 50)
    
    # Ringkasan
    if total_null == 0 and duplicate_count == 0 and invalid_price == 0:
        print("DATA VALID: Siap untuk proses pemuatan (Loading).")
        return True
    else:
        print("DATA BERMASALAH: Disarankan cek kembali sebelum loading.")
        return False

if __name__ == "__main__":
    # ID Spreadsheet Anda
    ID_SHEET = "1bI_lCS8M71rPWRzlCgHTvBXUdp3Eot6p0SJD89vv-44"
    
    # 1. EXTRACT
    print("\n--- Tahap 1: Ekstraksi Data ---")
    data_raw = extract_product_data(page_limit=50) 
    
    # 2. TRANSFORM
    print("\n--- Tahap 2: Transformasi Data ---")
    data_clean = transform_product_data(data_raw)
    
    # 3. CHECK (Validasi Data)
    if data_clean is not None and not data_clean.empty:
        is_valid = cek_kualitas_data(data_clean)
        
        # 4. LOAD
        print("\n--- Tahap 3: Penyimpanan Data (Load) ---")
        eksekusi_penyimpanan(data_clean, ID_SHEET)
    else:
        print("Error: Data kosong setelah transformasi. Proses dihentikan.")