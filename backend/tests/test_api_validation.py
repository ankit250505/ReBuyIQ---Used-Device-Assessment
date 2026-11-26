"""Validation tests for assessment API input."""

import unittest

from pydantic import ValidationError

from app.schemas import AssessmentRequest


class AssessmentValidationTests(unittest.TestCase):
    """Verify that invalid assessment facts are rejected before inference."""

    def test_unknown_fact_name_is_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Laptop",
                facts={"not_a_supported_fact": "Yes"},
            )
        self.assertIn("Unsupported fact name", str(context.exception))

    def test_invalid_boolean_value_is_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Laptop",
                facts={"battery_swollen": "Maybe"},
            )
        self.assertIn("battery_swollen", str(context.exception))

    def test_invalid_enum_value_is_rejected(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Smartphone",
                facts={"imei_status": "Unverified"},
            )
        self.assertIn("imei_status", str(context.exception))

    def test_negative_or_non_numeric_price_is_rejected(self) -> None:
        for value in (-1, "not-a-number"):
            with self.subTest(value=value):
                with self.assertRaises(ValidationError):
                    AssessmentRequest(
                        device_type="Laptop",
                        facts={"asking_price": value},
                    )

    def test_unknown_is_allowed_for_assessment_facts(self) -> None:
        request = AssessmentRequest(
            device_type="Smartphone",
            facts={
                "battery_swollen": "Unknown",
                "imei_status": "Unknown",
                "asking_price": 250.0,
            },
        )
        self.assertEqual(request.facts["battery_swollen"], "Unknown")

    def test_available_price_requires_numeric_price(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Laptop",
                facts={"asking_price_available": "Yes"},
            )
        self.assertIn("asking_price", str(context.exception))

    def test_available_repairs_require_numeric_estimate(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Laptop",
                facts={"estimated_repair_expenses_available": "Yes"},
            )
        self.assertIn("estimated_repair_expenses", str(context.exception))

    def test_internal_risk_counts_cannot_be_supplied(self) -> None:
        with self.assertRaises(ValidationError) as context:
            AssessmentRequest(
                device_type="Laptop",
                facts={"hardware_problem_count": 2},
            )
        self.assertIn("Unsupported fact name", str(context.exception))


if __name__ == "__main__":
    unittest.main()
