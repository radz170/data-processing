import pandas as pd
import gspread 
from sqlalchemy import create_engine, text
from oauth2client.service_account import ServiceAccountCredentials

NAMA_FILE_JSON = "my-project-proses-data.json"

def simpan_ke_csv(df_input):
    #Fungsi untuk menyimpan data ke file CSV lokal
    try:
        df_input.to_csv("data_hasil_etl.csv", index=False) 
        print("CSV Lokal berhasil disimpan.")
    except Exception as e:
        print(f"Gagal simpan CSV: {e}")

def simpan_ke_sheets(df_input, spreadsheet_id, nama_sheet):
    #Fungsi untuk mengunggah data ke Google Sheets
    try:
        df_proses = df_input.copy()
        # Konversi kolom datetime menjadi string agar kompatibel dengan Sheets
        for col in df_proses.columns:
            if pd.api.types.is_datetime64_any_dtype(df_proses[col]):
                df_proses[col] = df_proses[col].astype(str)

        lingkup = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        kredensial = ServiceAccountCredentials.from_json_keyfile_name(NAMA_FILE_JSON, lingkup)
        klien = gspread.authorize(kredensial)

        sheet = klien.open_by_key(spreadsheet_id).worksheet(nama_sheet)
        sheet.clear()
        konten = [df_proses.columns.tolist()] + df_proses.values.tolist()
        sheet.update(konten)
        print(f"Google Sheets berhasil diperbarui.")
    except Exception as e:
        print(f"Gagal upload ke Sheets: {e}")

def simpan_ke_postgresql(df_input):

    DB_URI = 'postgresql://postgres:latihanProses@localhost:5432/fashion_db'
    
    try:
        # 1. Membuat engine
        engine = create_engine(DB_URI)
        
        # 2. Menggunakan 'with' context manager untuk mengelola koneksi (auto-close)
        with engine.begin() as connection:
            # simpan data ke tabel
            df_input.to_sql(
            name='produk_fashion', 
            con=connection, 
            if_exists='replace', # Data lama akan dihapus, diganti yang baru
            index=False,
            method='multi'
            )
        
        # 3. Mengambil jumlah baris terakhir sebagai bukti
        with engine.connect() as connection:
            result = connection.execute(text("SELECT COUNT(*) FROM produk_fashion"))
            total_baris = result.scalar()
            
        print(f"Data berhasil masuk ke PostgreSQL!")
        print(f"Total record saat ini di tabel 'produk_fashion': {total_baris} baris.")
        return True

    except Exception as e:
        print(f"Gagal simpan ke Postgres: {e}")
        return False

def eksekusi_penyimpanan(df_input, spreadsheet_id, nama_sheet="Sheet1"):
    if df_input is None or df_input.empty:
        print("Data kosong, batal simpan.")
        return

    simpan_ke_csv(df_input)
    simpan_ke_sheets(df_input, spreadsheet_id, nama_sheet)
    simpan_ke_postgresql(df_input)