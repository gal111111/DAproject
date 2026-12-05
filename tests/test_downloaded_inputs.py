import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import data_cleaning


class DownloadedDatasetTest(unittest.TestCase):
    def test_cleaner_accepts_downloader_filenames(self):
        with tempfile.TemporaryDirectory() as temporary:
            raw = Path(temporary)
            (raw / "online_retail.csv").write_text(
                "InvoiceNo,StockCode,Quantity,InvoiceDate,UnitPrice,CustomerID\n"
                "100,0021,2,2011-01-03 13:20:00,3.5,123\n"
                "C100,0021,-1,2011-01-03 13:40:00,3.5,123\n",
                encoding="utf-8",
            )
            (raw / "online_shoppers.csv").write_text(
                "Revenue,Weekend\nTrue,False\nTrue,False\n", encoding="utf-8"
            )
            with patch.object(data_cleaning, "RAW_DIR", raw):
                sales = data_cleaning.clean_retail_for_sales(data_cleaning.load_retail())
                shoppers = data_cleaning.clean_shoppers(data_cleaning.load_shoppers())
            self.assertEqual(sales["StockCode"].tolist(), ["0021"])
            self.assertEqual(sales["TotalAmount"].tolist(), [7.0])
            self.assertEqual(shoppers["Weekend"].tolist(), [False])
