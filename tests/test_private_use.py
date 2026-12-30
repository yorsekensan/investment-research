import unittest

from data_providers.private_use import is_private_etf_use_confirmed


class PrivateETFUseGateTests(unittest.TestCase):
    def test_requires_both_acknowledgements(self):
        self.assertFalse(is_private_etf_use_confirmed(False, False))
        self.assertFalse(is_private_etf_use_confirmed(True, False))
        self.assertFalse(is_private_etf_use_confirmed(False, True))
        self.assertTrue(is_private_etf_use_confirmed(True, True))


if __name__ == "__main__":
    unittest.main()
