import unittest
from context import finance
from unittest.mock import Mock, MagicMock
import pandas as pl
from context import finance

valid_columns = finance.interfaces.valid_columns.valid_columns


asset = finance.entities.asset
yahoodataservice = finance.interfaces.yahoodataservice

fake_data = [
                       ['2025-1-1', '2025-1-2', '2025-1-3'],
                       [100., 101., 100.],
                       [99., 100., 99.],
                       [101., 102., 103.],
                       [99., 98., 97.],
                       [100., 100., 100.],
                       [10., 20., 20.],
                      ]

return_data = pl.DataFrame(dict(zip(valid_columns, fake_data)))


class TestAsset(unittest.TestCase):
     
  def setUp(self):
    self.yahoo_ds = yahoodataservice.YahooDataService()
    self.yahoo_ds.get_data = MagicMock(return_value=return_data)
    #self.asset = asset.Asset(self.yahoo_ds, 'spy', '2025-1-1', '2025-1-3')

  def test_init_asset(self):
        
    ast = asset.Asset(self.yahoo_ds, 'spy', '2025-1-1', '2025-1-3')
    self.yahoo_ds.get_data.assert_called_once_with('spy', '2025-1-1', '2025-1-3')

  def test_raises_ValueError(self):

    test_asset = asset.Asset(self.yahoo_ds, 'spy', '2025-1-1', '2025-1-3')
    with self.assertRaises(ValueError):
      test_asset.data = 'Some String'
    
  def test_get_start_date(self):

    test_asset = asset.Asset(self.yahoo_ds, 'spy', '2025-1-1', '2025-1-3')
    self.assertEqual(test_asset.start_date, '2025-1-1')

if __name__ == '__main__':
    unittest.main()