import json
import unittest

from track import merge, read_shoes


def page(final=160, old=160):
    config = {
        "attributes": {
            "277": {"code": "color", "options": [{"id": "1", "label": "BLACK/BLACK", "products": ["12", "10", "11"]}, {"id": "2", "label": "WHITE/BLUE", "products": ["20"]}]},
            "646": {"code": "ot_size", "options": [{"id": "5", "label": "37.5", "products": ["11", "20"]}, {"id": "6", "label": "37.5", "products": []}, {"id": "7", "label": "36", "products": ["10"]}, {"id": "8", "label": "44", "products": ["12"]}]},
        },
        "optionPrices": {i: {"oldPrice": {"amount": old}, "finalPrice": {"amount": final}} for i in ("10", "11", "12", "20")},
        "isInStock": {"1": {"10": 1, "11": 1, "12": 0}, "2": {"20": 0}},
        "styleCodes": {"12": "A.1", "10": "A.1", "11": "A.1", "20": "A.2"},
        "images": {"11": [{"img": "https://img/A_1-3?wid=1024"}, {"img": "https://img/other"}], "20": []},
        # Web hãng không ghi link cho size đã hết.
        "productUrl": {"9": {"10": "https://shop/a-1.html", "11": "https://shop/a-1.html"}},
    }
    return '<span data-ui-id="page-title-wrapper" >MEXICO 66</span> {"jsonConfig": ' + json.dumps(config) + ', "x": 1}'


class ReadShoes(unittest.TestCase):
    def test_one_shoe_per_colour_with_only_sizes_in_stock(self):
        black, white = read_shoes(page())
        self.assertEqual(black, {"sku": "A.1", "model": "MEXICO 66", "color": "BLACK/BLACK", "url": "https://shop/a-1.html", "image": "https://img/A_1-3", "price": 160, "full_price": 160, "sizes": [36.0, 37.5]})
        self.assertEqual((white["sizes"], white["url"], white["image"]), ([], None, None))

    def test_sale_price_and_full_price(self):
        shoe = read_shoes(page(final=128))[0]
        self.assertEqual((shoe["price"], shoe["full_price"]), (128, 160))

    def test_page_without_data_is_an_error(self):
        with self.assertRaises(ValueError):
            read_shoes("<html>Just a moment...</html>")


class Merge(unittest.TestCase):
    def test_history_gets_a_line_only_when_the_price_changes(self):
        shoes = merge([], read_shoes(page()), "2026-12-26")
        shoes = merge(shoes, read_shoes(page()), "2026-12-27")
        self.assertEqual(shoes[0]["history"], [["2026-12-26", 160]])
        shoes = merge(shoes, read_shoes(page(final=128)), "2027-01-06")
        self.assertEqual(shoes[0]["history"], [["2026-12-26", 160], ["2027-01-06", 128]])


if __name__ == "__main__":
    unittest.main()
