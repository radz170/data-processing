import unittest
from unittest.mock import patch, MagicMock
import pandas as pd
from utils.load import simpan_ke_csv, simpan_ke_sheets, simpan_ke_postgresql, eksekusi_penyimpanan

class TestLoad(unittest.TestCase):
    def setUp(self):
        # Tambahkan kolom datetime untuk menguji konversi string di simpan_ke_sheets
        self.df = pd.DataFrame({
            "produk": ["Baju"], 
            "harga": [150000],
            "timestamp": [pd.Timestamp.now()] 
        })

    @patch('pandas.DataFrame.to_csv')
    def test_simpan_csv_error(self, mock_csv):
        # Tes skenario error untuk masuk ke blok 'except'
        mock_csv.side_effect = Exception("Disk Full")
        simpan_ke_csv(self.df) # Harus tetap jalan karena ada try-except

    @patch('utils.load.gspread.authorize')
    @patch('utils.load.ServiceAccountCredentials.from_json_keyfile_name')
    def test_simpan_sheets_full(self, mock_creds, mock_auth):
        mock_client = MagicMock()
        mock_auth.return_value = mock_client
        mock_sheet = MagicMock()
        mock_client.open_by_key.return_value.worksheet.return_value = mock_sheet
        
        # Tes konversi datetime dan update konten
        simpan_ke_sheets(self.df, "id_sheet", "Sheet1")
        self.assertTrue(mock_sheet.update.called)

    @patch('utils.load.create_engine')
    def test_simpan_postgresql(self, mock_engine):
        # Mock engine dan context manager 'with engine.begin()'
        mock_conn = MagicMock()
        mock_engine.return_value.begin.return_value.__enter__.return_value = mock_conn
        
        # Mock hasil eksekusi count baris
        mock_result = MagicMock()
        mock_result.scalar.return_value = 10
        mock_engine.return_value.connect.return_value.__enter__.return_value.execute.return_value = mock_result
        
        status = simpan_ke_postgresql(self.df)
        self.assertTrue(status)
        
        # Tes skenario error db
        mock_engine.side_effect = Exception("DB Down")
        status_error = simpan_ke_postgresql(self.df)
        self.assertFalse(status_error)

    @patch('utils.load.simpan_ke_csv')
    def test_eksekusi_penyimpanan_flow(self, mock_csv):
        # Tes normal flow untuk memastikan semua fungsi penyimpanan dipanggil
        with patch('utils.load.simpan_ke_sheets'), patch('utils.load.simpan_ke_postgresql'):
            eksekusi_penyimpanan(self.df, "id")
            self.assertTrue(mock_csv.called)