"""Regression tests for the ReBuyIQ reasoning flow."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.engine.inference_engine import InferenceEngine
from app.engine.working_memory import WorkingMemory
from app.knowledge.knowledge_base import (
    KNOWLEDGE_BASE,
    KNOWLEDGE_FACT_INPUTS,
)
from app.knowledge.rules import RULES


def assess(device_type: str = "Smartphone", **facts: object) -> dict:
    """Run an assessment from keyword facts."""

    memory = WorkingMemory()
    for name, value in facts.items():
        memory.set_fact(name, value)
    return InferenceEngine(memory, device_type=device_type).infer()


def complete_assessment_facts(**overrides: object) -> dict:
    """Provide known-safe facts for recommendation-focused scenarios."""

    facts = {
        "device_functional": "Yes",
        "screen_cracked": "No",
        "liquid_damage": "No",
        "battery_swollen": "No",
        "battery_health": "Good",
        "imei_status": "Clear",
        "ownership_verified": "Yes",
        "ownership_mismatch": "No",
        "ownership_information_sufficient": "Yes",
        "account_lock_present": "No",
        "seller_allows_inspection": "Yes",
        "asking_price_high": "No",
    }
    facts.update(overrides)
    return facts


class InferenceEngineScenarioTests(unittest.TestCase):
    """Verify the documented recommendation scenarios."""

    def test_good_device_is_buy(self) -> None:
        result = assess(
            device_functional="Yes",
            screen_cracked="No",
            liquid_damage="No",
            battery_swollen="No",
            battery_health="Good",
            imei_status="Clear",
            ownership_verified="Yes",
            seller_allows_inspection="Yes",
            asking_price_high="No",
        )
        self.assertEqual(result["recommendation"], "Buy")

    def test_unknown_critical_information_is_insufficient(self) -> None:
        result = assess(
            device_functional="Yes",
            screen_cracked="No",
            liquid_damage="No",
            battery_swollen="No",
            battery_health="Good",
            imei_status="Unknown",
            ownership_verified="Yes",
            seller_allows_inspection="Yes",
            asking_price_high="No",
        )
        self.assertEqual(result["recommendation"], "Insufficient Information")
        self.assertIn("R34", result["fired_rules"])

    def test_swollen_battery_is_avoid_with_alert(self) -> None:
        result = assess(battery_swollen="Yes")
        self.assertEqual(result["recommendation"], "Avoid")
        self.assertTrue(result["safety_alert"])
        self.assertIn("R29", result["fired_rules"])
        self.assertIn(
            "The battery is swollen, which is a serious safety hazard and should be replaced before use.",
            result["explanation_reasons"],
        )

    def test_blacklisted_imei_overrides_price(self) -> None:
        result = assess(
            device_functional="Yes",
            battery_swollen="No",
            battery_health="Good",
            imei_status="Blacklisted",
            asking_price_high="No",
        )
        self.assertEqual(result["recommendation"], "Avoid")
        self.assertTrue(result["safety_alert"])
        self.assertIn("R30", result["fired_rules"])

    def test_overpriced_device_can_be_negotiated(self) -> None:
        result = assess(
            device_functional="Yes",
            screen_cracked="No",
            liquid_damage="No",
            battery_swollen="No",
            battery_health="Good",
            imei_status="Clear",
            ownership_verified="Yes",
            seller_allows_inspection="Yes",
            asking_price_high="Yes",
            seller_open_to_negotiation="Yes",
        )
        self.assertEqual(result["recommendation"], "Negotiate")
        self.assertTrue(
            any("asking price is high" in reason for reason in result["explanation_reasons"])
        )

    def test_rules_fire_only_once(self) -> None:
        memory = WorkingMemory()
        memory.set_fact("battery_swollen", "Yes")
        result = InferenceEngine(memory).infer()
        self.assertEqual(len(result["fired_rules"]), len(set(result["fired_rules"])))

    def test_rule_base_matches_documented_groups(self) -> None:
        self.assertEqual(len(RULES), 38)
        self.assertEqual(
            [rule["id"] for rule in RULES],
            [f"R{number}" for number in range(1, 39)],
        )
        self.assertEqual(
            [rule["id"] for rule in RULES[:10]],
            [f"R{number}" for number in range(1, 11)],
        )
        self.assertEqual(
            [rule["id"] for rule in RULES[10:20]],
            [f"R{number}" for number in range(11, 21)],
        )

    def test_effective_cost_can_trigger_poor_financial_value(self) -> None:
        result = assess(
            asking_price_available="Yes",
            estimated_repair_expenses_available="Yes",
            asking_price=500,
            estimated_repair_expenses=100,
            reasonable_device_value=550,
        )
        self.assertIn("R23", result["fired_rules"])
        self.assertIn("R24", result["fired_rules"])
        self.assertEqual(result["derived_facts"]["total_effective_cost"], 600)

    def test_account_lock_prevents_buy_recommendation(self) -> None:
        result = assess(**complete_assessment_facts(account_lock_present="Yes"))
        self.assertEqual(result["recommendation"], "Avoid")
        self.assertTrue(result["safety_alert"])
        self.assertIn("R32", result["fired_rules"])
        self.assertTrue(
            any("activation lock" in reason for reason in result["explanation_reasons"])
        )
        self.assertNotIn(
            "Important safety, ownership, condition, or price information is missing or unknown.",
            result["explanation_reasons"],
        )

    def test_ownership_mismatch_cannot_be_overridden_by_positive_answers(self) -> None:
        result = assess(**complete_assessment_facts(ownership_mismatch="Yes"))
        self.assertEqual(result["recommendation"], "Avoid")
        self.assertIn("R32", result["fired_rules"])
        self.assertNotIn(
            "Important safety, ownership, condition, or price information is missing or unknown.",
            result["explanation_reasons"],
        )

    def test_insufficient_ownership_information_does_not_allow_buy(self) -> None:
        result = assess(
            **complete_assessment_facts(ownership_information_sufficient="No")
        )
        self.assertEqual(result["recommendation"], "Insufficient Information")

    def test_poor_battery_health_results_in_caution(self) -> None:
        result = assess(**complete_assessment_facts(battery_health="Poor"))
        self.assertEqual(result["recommendation"], "Buy with Caution")
        self.assertIn("R8", result["fired_rules"])

    def test_overheating_results_in_caution(self) -> None:
        result = assess(**complete_assessment_facts(overheating="Yes"))
        self.assertEqual(result["recommendation"], "Buy with Caution")
        self.assertIn("R7", result["fired_rules"])

    def test_nonfunctional_device_is_avoided(self) -> None:
        result = assess(**complete_assessment_facts(device_functional="No"))
        self.assertEqual(result["recommendation"], "Avoid")
        self.assertIn("R10", result["fired_rules"])

    def test_charging_faults_result_in_caution(self) -> None:
        result = assess(
            **complete_assessment_facts(
                charging_port_damaged="Yes",
                charging_reliable="No",
            )
        )
        self.assertEqual(result["recommendation"], "Buy with Caution")
        self.assertIn("R14", result["fired_rules"])

    def test_risk_counts_are_derived_from_individual_facts(self) -> None:
        result = assess(
            **complete_assessment_facts(
                battery_health="Poor",
                overheating="Yes",
            )
        )
        self.assertEqual(result["derived_facts"]["hardware_problem_count"], 2)
        self.assertEqual(
            result["derived_facts"]["technical_or_physical_risk_count"],
            2,
        )
        self.assertIn("R16", result["fired_rules"])

    def test_missing_available_numeric_values_do_not_crash_inference(self) -> None:
        result = assess(
            asking_price_available="Yes",
            estimated_repair_expenses_available="Yes",
        )
        self.assertEqual(result["recommendation"], "Insufficient Information")
        self.assertNotIn("R23", result["fired_rules"])
        self.assertNotIn("total_effective_cost", result["derived_facts"])

    def test_blacklisted_imei_does_not_apply_to_laptops(self) -> None:
        result = assess(
            "Laptop",
            **complete_assessment_facts(imei_status="Blacklisted"),
        )
        self.assertEqual(result["recommendation"], "Buy")
        self.assertNotIn("R30", result["fired_rules"])

    def test_explanation_includes_relevant_fired_rules(self) -> None:
        result = assess(**complete_assessment_facts(account_lock_present="Yes"))
        self.assertTrue(any(rule.startswith("R32:") for rule in result["relevant_rules"]))
        self.assertIn("Key rules:", result["explanation"])

    def test_positive_seller_answers_are_not_reported_as_warnings(self) -> None:
        result = assess(
            **complete_assessment_facts(
                repair_history_disclosed="Yes",
                replacement_component_quality_known="Yes",
                purchase_documentation_available="Yes",
                warranty_documentation_available="Yes",
                seller_allows_inspection="Yes",
            )
        )
        self.assertEqual(result["recommendation"], "Buy")
        self.assertFalse(any("Missing" in reason for reason in result["explanation_reasons"]))
        self.assertFalse(any("does not allow inspection" in reason for reason in result["explanation_reasons"]))

    def test_all_knowledge_facts_are_mapped_to_rule_vocabulary(self) -> None:
        rule_text = repr(RULES)
        self.assertEqual(len(KNOWLEDGE_BASE), 25)
        self.assertEqual(set(KNOWLEDGE_FACT_INPUTS), {f"K{i}" for i in range(1, 26)})
        for input_names in KNOWLEDGE_FACT_INPUTS.values():
            self.assertTrue(input_names)
            for input_name in input_names:
                self.assertIn(input_name, rule_text)


if __name__ == "__main__":
    unittest.main()
