import unittest
import pandas as pd
from utils.transform import bersihkan_harga, ambil_angka_rating, transform_product_data

class TestTransform(unittest.TestCase):
    def test_helpers(self):
        # Tes harga dengan kurs 16000
        self.assertEqual(bersihkan_harga("$10.5"), 168000.0)
        self.assertIsNone(bersihkan_harga(None))
        self.assertIsNone(bersihkan_harga("Gratis"))
        
        # Tes rating
        self.assertEqual(ambil_angka_rating("Rating: 4.5"), 4.5)
        self.assertEqual(ambil_angka_rating("5"), 5.0)
        self.assertIsNone(ambil_angka_rating(""))

    def test_transform_flow_full(self):
        # Data untuk menguji pembersihan string (Size:, Gender:, Color:)
        data = {
            "title": ["Produk A", "Produk A", "Unknown Item", "Produk B"],
            "price": ["$10", "$10", "$20", None], # Duplikat & null price
            "rating": ["Rating: 4", "Rating: 4", "Rating: 5", "Rating: 3"],
            "colors": ["Color: 2", "Color: 2", "Color: 1", "3"],
            "size": ["Size: L", "Size: L", "Size: M", "S"],
            "gender": ["Gender: Men", "Gender: Men", "Gender: Women", "Unisex"]
        }
        df_raw = pd.DataFrame(data)
        df_clean = transform_product_data(df_raw)
        
        # Hasil harus 1 baris (karena Produk A duplikat, Unknown difilter, Produk B price null)
        self.assertEqual(len(df_clean), 1)
        self.assertEqual(df_clean.iloc[0]['size'], "L")
        self.assertEqual(df_clean.iloc[0]['colors'], 2)

    def test_transform_error_handling(self):
        # Menguji blok try-except dengan memberikan input yang rusak (bukan DataFrame)
        self.assertTrue(transform_product_data("bukan dataframe").empty)