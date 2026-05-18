import unittest
from unittest.mock import patch
import pandas as pd
from utils.extract import ambil_konten, parsing_produk, extract_product_data

class TestExtract(unittest.TestCase):
    def test_ambil_konten(self):
        with patch('requests.get') as mock_get:
            # Skenario Sukses
            mock_get.return_value.status_code = 200
            mock_get.return_value.text = "<html></html>"
            self.assertEqual(ambil_konten("http://test.com"), "<html></html>")
            
            # Skenario Gagal
            mock_get.side_effect = Exception("Timeout")
            self.assertIsNone(ambil_konten("http://test.com"))

    def test_parsing_produk(self):
        # Selaras dengan selektor
        html = '''
        <div class="collection-card">
            <h2 class="product-title">Baju Keren</h2>
            <span class="price">$20</span>
            <p>Rating: 4.5</p>
            <p>Color: Red</p>
        </div>
        '''
        res = parsing_produk(html)
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['title'], "Baju Keren")
        
        # Menguji handling
        self.assertEqual(parsing_produk(None), [])

    @patch('utils.extract.ambil_konten')
    def test_extract_flow(self, mock_ambil):
        # Menguji penghentian loop jika konten tidak ada
        mock_ambil.return_value = None
        df = extract_product_data(page_limit=2)
        self.assertTrue(df.empty)