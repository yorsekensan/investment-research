import unittest
from datetime import date
from decimal import Decimal

from data_providers.farside_manual import FarsideFormatError, parse_farside_csv


class FarsideManualParserTests(unittest.TestCase):
    def test_parses_positive_negative_and_total(self):
        csv_text = (
            "Date,IBIT,FBTC,Total\n"
            "2024-01-11,100.5,(20.0),80.5\n"
        )
        rows = parse_farside_csv(csv_text, retrieved_at="2026-12-29T00:00:00Z")
        by_fund = {row.fund: row for row in rows}
        self.assertEqual(by_fund["IBIT"].net_flow_usd_m, Decimal("100.5"))
        self.assertEqual(by_fund["FBTC"].net_flow_usd_m, Decimal("-20.0"))
        self.assertEqual(by_fund["Total"].net_flow_usd_m, Decimal("80.5"))
        self.assertEqual(by_fund["Total"].reporting_date, date(2024, 1, 11))

    def test_current_tbit_and_legacy_arkb_headers_are_supported(self):
        rows = parse_farside_csv(
            "Date,TBIT,ARKB,Total\n2026-12-15,1.2,-,1.2\n"
        )
        by_fund = {row.fund: row for row in rows}
        self.assertEqual(by_fund["TBIT"].net_flow_usd_m, Decimal("1.2"))
        self.assertIsNone(by_fund["ARKB"].net_flow_usd_m)

    def test_farside_display_date_format_is_supported(self):
        rows = parse_farside_csv("Date,IBIT,Total\\n09 Dec 2026,1.0,1.0\\n")
        self.assertEqual(rows[0].reporting_date, date(2026, 12, 9))

    def test_dash_is_null_not_zero(self):
        rows = parse_farside_csv("Date,IBIT,Total\n2026-12-28,-,0\n")
        by_fund = {row.fund: row for row in rows}
        self.assertIsNone(by_fund["IBIT"].net_flow_usd_m)
        self.assertEqual(by_fund["IBIT"].status, "not_reported")
        self.assertEqual(by_fund["Total"].net_flow_usd_m, Decimal("0"))

    def test_missing_total_rejected(self):
        with self.assertRaises(FarsideFormatError):
            parse_farside_csv("Date,IBIT\n2026-12-28,1\n")

    def test_invalid_value_rejected(self):
        with self.assertRaises(FarsideFormatError):
            parse_farside_csv("Date,IBIT,Total\n2026-12-28,abc,1\n")

    def test_empty_input_rejected(self):
        with self.assertRaises(FarsideFormatError):
            parse_farside_csv("  ")


if __name__ == "__main__":
    unittest.main()
