import unittest

from tools.sap_contract_sample_generator import InputValidationError, build_markdown_guide, parse_request


class SapContractSampleGeneratorTests(unittest.TestCase):
    def test_build_markdown_guide_includes_header_and_items(self):
        payload = {
            "company_code": "1000",
            "purchasing_org": "P100",
            "purchasing_group": "A01",
            "vendor": "300045",
            "contract_type": "MK",
            "validity_start": "2026-01-01",
            "validity_end": "2026-12-31",
            "items": [
                {
                    "material_code": "MAT-1001",
                    "description": "라벨 프린터 리본",
                    "quantity": 1200,
                    "unit": "EA",
                    "net_price": 5.5,
                    "currency": "USD",
                }
            ],
        }

        request = parse_request(payload)
        guide = build_markdown_guide(request)

        self.assertIn("# SAP 구매계약 입력 샘플 (ME31K)", guide)
        self.assertIn("| Company Code | `1000` |", guide)
        self.assertIn("| 1 | `MAT-1001` |", guide)

    def test_parse_request_requires_top_level_fields(self):
        with self.assertRaises(InputValidationError):
            parse_request({"company_code": "1000"})


if __name__ == "__main__":
    unittest.main()
