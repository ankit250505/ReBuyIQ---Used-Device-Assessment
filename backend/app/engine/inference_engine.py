"""Forward-chaining inference engine for ReBuyIQ."""

import ast
import re
from typing import Any, Dict, List, Set, Tuple

from ..knowledge.rules import DEVICE_SPECIFIC_RULES, RULES
from .working_memory import WorkingMemory


class InferenceEngine:
    """Evaluate ReBuyIQ production rules against a working memory."""

    _FACT_EXPLANATIONS = {
        "battery_swollen": "The battery is swollen, which is a serious safety hazard and should be replaced before use.",
        "liquid_damage": "Liquid damage can cause hidden corrosion and delayed electronic failures.",
        "screen_cracked": "A cracked screen reduces usability and may require an expensive replacement.",
        "screen_physically_damaged": "Serious physical screen damage can reduce usability and may require repair.",
        "charging_port_damaged": "A damaged charging port can make charging unreliable or impossible.",
        "charging_port_loose": "A loose charging port can interrupt charging and may require repair.",
        "overheating": "Abnormal overheating may indicate a battery, cooling, or other hardware problem.",
        "battery_health": "Poor battery health reduces operating time and may add an immediate replacement cost.",
        "device_functional": "The device does not function normally, so its usability or repair needs require closer review.",
        "seller_allows_inspection": "The seller does not allow inspection, preventing the buyer from checking hidden defects.",
        "seller_misrepresented_device": "The seller may have hidden defects or provided misleading information.",
        "seller_reputation": "A poor seller reputation makes the device claims less reliable.",
        "repair_history_disclosed": "Previous repairs were not disclosed, making component reliability uncertain.",
        "repair_quality": "Poor previous repair quality can reduce reliability and lead to recurring costs.",
        "replacement_component_quality_known": "The quality of replacement components is unknown, increasing repair risk.",
        "parts_availability": "Poor parts availability may make future repairs slower or more expensive.",
        "software_updates_supported": "The device no longer receives software or security updates, limiting its safe useful life.",
        "performance_suitable": "The device's performance does not meet the intended use.",
        "asking_price_high": "The asking price is high compared with the device's reasonable market value.",
        "cosmetic_damage": "Minor cosmetic damage affects appearance but is generally manageable when functionality is intact.",
        "proof_of_purchase_available": "Missing proof of purchase reduces confidence in the device's ownership history.",
        "purchase_documentation_available": "Missing purchase documentation reduces transaction transparency.",
        "warranty_documentation_available": "Missing warranty documentation reduces protection against future repair costs.",
        "return_policy": "The lack of return protection increases the buyer's exposure to undiscovered defects.",
    }

    _CONDITION_PATTERN = re.compile(
        r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(==|!=|>=|<=|>|<)\s*(.+?)\s*$"
    )
    _ARITHMETIC_CONCLUSION_PATTERN = re.compile(
        r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*"
        r"([A-Za-z_][A-Za-z0-9_]*|-?\d+(?:\.\d+)?)\s*\+\s*"
        r"([A-Za-z_][A-Za-z0-9_]*|-?\d+(?:\.\d+)?)\s*$"
    )
    _RECOMMENDATION_PRIORITY = (
        "Avoid",
        "Insufficient Information",
        "Negotiate",
        "Buy with Caution",
        "Buy",
        "Uncertain",
    )

    def __init__(
        self,
        working_memory: WorkingMemory,
        device_type: str = "Smartphone",
    ) -> None:
        """Create an engine that operates on ``working_memory``."""

        self.working_memory = working_memory
        self.device_type = device_type

    def infer(self) -> Dict[str, Any]:
        """Run forward chaining and return the complete inference result."""

        initial_facts = self.working_memory.get_all_facts()
        self._initialize_derived_facts()
        self._derive_risk_counts()
        fired_rule_ids: List[str] = []
        fired_rules: Set[str] = set()

        non_final_rules = [
            rule for rule in RULES if rule["category"] != "Final Recommendation"
        ]
        while True:
            fired_this_pass = False
            for rule in sorted(
                non_final_rules, key=lambda item: item["priority"], reverse=True
            ):
                if rule["id"] in fired_rules:
                    continue
                if not self._rule_applies(rule["id"]):
                    continue
                if not all(self._condition_is_satisfied(condition) for condition in rule["conditions"]):
                    continue

                self._add_conclusion(rule["conclusion"])
                fired_rules.add(rule["id"])
                fired_rule_ids.append(rule["id"])
                fired_this_pass = True

            if not fired_this_pass:
                break

        for rule in sorted(
            (item for item in RULES if item["category"] == "Final Recommendation"),
            key=lambda item: item["priority"],
            reverse=True,
        ):
            if all(self._condition_is_satisfied(condition) for condition in rule["conditions"]):
                if not self._rule_applies(rule["id"]):
                    continue
                self._add_conclusion(rule["conclusion"])
                fired_rules.add(rule["id"])
                fired_rule_ids.append(rule["id"])
                break

        final_facts = self.working_memory.get_all_facts()
        derived_facts = {
            name: value
            for name, value in final_facts.items()
            if name not in initial_facts or initial_facts[name] != value
        }
        recommendation = self._select_recommendation(final_facts)
        safety_alert, safety_message = self._get_safety_status(final_facts)
        explanation_reasons = self._build_explanation_reasons(
            initial_facts, final_facts, recommendation
        )
        relevant_rules = self._build_relevant_rules(fired_rule_ids)

        return {
            "recommendation": recommendation,
            "safety_alert": safety_alert,
            "safety_message": safety_message,
            "fired_rules": fired_rule_ids,
            "relevant_rules": relevant_rules,
            "derived_facts": derived_facts,
            "explanation_reasons": explanation_reasons,
            "explanation": self._build_explanation(
                recommendation,
                safety_alert,
                explanation_reasons,
                relevant_rules,
            ),
        }

    def _derive_information_completeness(self) -> None:
        """Mark critical assessment information as complete or incomplete."""

        if self.working_memory.has_fact("device_information_complete"):
            return

        required_facts = [
            "device_functional",
            "screen_cracked",
            "liquid_damage",
            "battery_swollen",
            "battery_health",
            "ownership_verified",
            "seller_allows_inspection",
            "asking_price_high",
        ]
        if self.device_type == "Smartphone":
            required_facts.append("imei_status")
        complete = all(
            self.working_memory.has_fact(name)
            and not self.working_memory.is_unknown(name)
            for name in required_facts
        )
        if self.working_memory.get_fact("ownership_verified") != "Yes":
            complete = False

        ownership_checks = (
            "ownership_mismatch",
            "ownership_information_sufficient",
            "account_lock_present",
        )
        for fact_name in ownership_checks:
            if self.working_memory.has_fact(fact_name) and self.working_memory.is_unknown(
                fact_name
            ):
                complete = False
        if self.working_memory.get_fact("ownership_information_sufficient") == "No":
            complete = False

        for availability_fact, numeric_fact in (
            ("asking_price_available", "asking_price"),
            ("estimated_repair_expenses_available", "estimated_repair_expenses"),
        ):
            availability = self.working_memory.get_fact(availability_fact)
            if availability == "Yes" and self.working_memory.is_unknown(numeric_fact):
                complete = False
            elif self.working_memory.has_fact(availability_fact) and availability == "Unknown":
                complete = False

        if (
            self.working_memory.has_fact("asking_price")
            and self.working_memory.has_fact("estimated_repair_expenses")
            and self.working_memory.is_unknown("reasonable_device_value")
        ):
            complete = False

        self.working_memory.set_fact(
            "critical_information_missing",
            "No" if complete else "Yes",
        )
        self.working_memory.set_fact(
            "device_information_complete",
            "Yes" if complete else "No",
        )

    def _derive_risk_counts(self) -> None:
        """Derive aggregate risk counts from observed problem categories."""

        def is_yes(name: str) -> bool:
            return self.working_memory.get_fact(name) == "Yes"

        screen_issue = (
            is_yes("screen_cracked")
            or is_yes("screen_physically_damaged")
            or (
                self.device_type == "Smartphone"
                and self.working_memory.get_fact("touchscreen_responsive") == "No"
            )
        )
        liquid_issue = is_yes("liquid_damage")
        charging_issue = (
            is_yes("charging_port_damaged")
            or is_yes("charging_port_loose")
            or self.working_memory.get_fact("charging_reliable") == "No"
        )
        battery_issue = (
            is_yes("battery_swollen")
            or self.working_memory.get_fact("battery_health") == "Poor"
        )
        heating_issue = is_yes("overheating")
        functionality_issue = (
            self.working_memory.get_fact("device_functional") == "No"
        ) or (
            self.working_memory.get_fact("essential_component_functional") == "No"
            or self.working_memory.get_fact("performance_suitable") == "No"
        )

        hardware_issues = (
            screen_issue,
            liquid_issue,
            charging_issue,
            battery_issue,
            heating_issue,
            functionality_issue,
        )
        technical_risks = hardware_issues + (
            self.working_memory.get_fact("software_updates_supported") == "No",
        )
        self.working_memory.set_fact(
            "hardware_problem_count",
            sum(hardware_issues),
        )
        self.working_memory.set_fact(
            "technical_or_physical_risk_count",
            sum(technical_risks),
        )

    def _rule_applies(self, rule_id: str) -> bool:
        """Check device restrictions declared for smartphone-specific rules."""

        return (
            rule_id not in DEVICE_SPECIFIC_RULES
            or DEVICE_SPECIFIC_RULES[rule_id] == self.device_type
        )

    def _initialize_derived_facts(self) -> None:
        """Seed negative decision facts so absence is not confused with No."""

        self._derive_information_completeness()
        defaults = (
            "purchase_restriction",
            "major_physical_risk",
            "multiple_hardware_risks",
            "device_reliability_concern",
            "overall_condition_concern",
        )
        for fact_name in defaults:
            if not self.working_memory.has_fact(fact_name):
                self.working_memory.set_fact(fact_name, "No")
        if not self.working_memory.has_fact("assessment_status"):
            self.working_memory.set_fact("assessment_status", "Undetermined")

    def run(self) -> Dict[str, Any]:
        """Run inference; provided as a concise alias for :meth:`infer`."""

        return self.infer()

    def _condition_is_satisfied(self, condition: str) -> bool:
        """Evaluate a simple condition or an ``or`` expression."""

        alternatives = re.split(r"\s+or\s+", condition, flags=re.IGNORECASE)
        return any(self._simple_condition_is_satisfied(item) for item in alternatives)

    def _simple_condition_is_satisfied(self, condition: str) -> bool:
        """Evaluate one equality or inequality without treating unknown as false."""

        match = self._CONDITION_PATTERN.match(condition)
        if match is None:
            raise ValueError(f"Unsupported rule condition: {condition!r}")

        fact_name, operator, expected_text = match.groups()
        actual = self.working_memory.get_fact(fact_name)
        if actual is None or actual == "Unknown":
            return False

        expected = self._parse_value(expected_text)
        if (
            re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", expected_text)
            and self.working_memory.has_fact(expected_text)
        ):
            expected = self.working_memory.get_fact(expected_text)
        if operator == "==":
            return actual == expected
        if operator == "!=":
            return actual != expected
        try:
            if operator == ">":
                return actual > expected
            if operator == ">=":
                return actual >= expected
            if operator == "<":
                return actual < expected
            return actual <= expected
        except TypeError:
            return False

    @staticmethod
    def _parse_value(value: str) -> Any:
        """Parse a quoted string, number, boolean, or plain string literal."""

        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return value.strip()

    def _add_conclusion(self, conclusion: str) -> None:
        """Parse and store a rule conclusion in working memory."""

        arithmetic_match = self._ARITHMETIC_CONCLUSION_PATTERN.match(conclusion)
        if arithmetic_match is not None:
            fact_name, left, right = arithmetic_match.groups()
            left_value = self._resolve_operand(left)
            right_value = self._resolve_operand(right)
            if not isinstance(left_value, (int, float)) or not isinstance(
                right_value, (int, float)
            ):
                return
            self.working_memory.set_fact(fact_name, left_value + right_value)
            return

        match = self._CONDITION_PATTERN.match(conclusion)
        if match is None or match.group(2) != "==":
            raise ValueError(f"Unsupported rule conclusion: {conclusion!r}")
        fact_name, _, value_text = match.groups()
        self.working_memory.set_fact(fact_name, self._parse_value(value_text))

    def _resolve_operand(self, operand: str) -> Any:
        """Resolve an arithmetic literal or a numeric fact."""

        parsed = self._parse_value(operand)
        if isinstance(parsed, str) and parsed == operand:
            return self.working_memory.get_fact(operand)
        return parsed

    def _select_recommendation(self, facts: Dict[str, Any]) -> str:
        """Select the highest-priority recommendation present in the facts."""

        recommendations = {
            value
            for name, value in facts.items()
            if name == "recommendation" and isinstance(value, str)
        }
        for recommendation in self._RECOMMENDATION_PRIORITY:
            if recommendation in recommendations:
                return recommendation
        return "Uncertain"

    @staticmethod
    def _get_safety_status(facts: Dict[str, Any]) -> Tuple[bool, str]:
        """Return a safety flag and a concise explanation of any critical risk."""

        if facts.get("battery_safety_risk") == "Yes":
            return True, "Avoid: the device has a potentially unsafe swollen battery."
        if facts.get("safety_alert") == "Yes":
            return True, "Avoid: a serious battery safety risk was detected."
        if facts.get("account_lock_present") == "Yes":
            return True, "Avoid: an account or activation lock may prevent the buyer from using the device."
        if facts.get("ownership_mismatch") == "Yes":
            return True, "Avoid: the device identity does not match the provided ownership documents."
        if facts.get("ownership_identity_critical_risk") == "Yes":
            return True, "Avoid: the device identity or ownership is critically unsafe."
        if facts.get("purchase_restriction") == "Yes":
            return True, "Avoid: a critical safety or ownership risk was detected."
        return False, "No critical safety or ownership risk was detected."

    @staticmethod
    def _build_explanation(
        recommendation: str,
        safety_alert: bool,
        explanation_reasons: List[str],
        relevant_rules: List[str],
    ) -> str:
        """Build a readable summary of the inference outcome."""

        reason_summary = " ".join(explanation_reasons[:3])
        if not reason_summary:
            reason_summary = (
                "The supplied safety, condition, ownership, seller, and value facts "
                "did not identify a blocking concern."
                if recommendation == "Buy"
                else "The available facts do not support a safe purchase decision."
            )
        rules_summary = (
            f" Key rules: {', '.join(relevant_rules)}."
            if relevant_rules
            else " No production rules were triggered."
        )
        risk_summary = " A critical safety or ownership warning takes precedence." if safety_alert else ""
        return (
            f"Recommendation: {recommendation}. {reason_summary}"
            f"{rules_summary}{risk_summary}"
        )

    @staticmethod
    def _build_relevant_rules(fired_rule_ids: List[str]) -> List[str]:
        """Return material fired rules and the final recommendation rule."""

        final_ids = {f"R{number}" for number in range(33, 39)}
        final_rule_id = next(
            (rule_id for rule_id in reversed(fired_rule_ids) if rule_id in final_ids),
            None,
        )
        material_ids = [
            rule_id
            for rule_id in fired_rule_ids
            if rule_id not in final_ids
            and rule_id
            in {
                "R6", "R7", "R8", "R9", "R11", "R12", "R13", "R14",
                "R15", "R16", "R18", "R20", "R23", "R24", "R29", "R30",
                "R31", "R32",
            }
        ][:4]
        if final_rule_id is not None:
            material_ids.append(final_rule_id)
        return [
            f"{rule_id}: {next(rule['name'] for rule in RULES if rule['id'] == rule_id)}"
            for rule_id in material_ids
        ]

    def _build_explanation_reasons(
        self,
        initial_facts: Dict[str, Any],
        final_facts: Dict[str, Any],
        recommendation: str,
    ) -> List[str]:
        """Create concise, user-facing reasons from observed and derived facts."""

        reasons: List[str] = []
        negative_concern_facts = {
            "ownership_verified",
            "ownership_information_sufficient",
            "seller_allows_inspection",
            "repair_history_disclosed",
            "replacement_component_quality_known",
            "purchase_documentation_available",
            "warranty_documentation_available",
            "return_policy",
        }
        for fact_name, message in self._FACT_EXPLANATIONS.items():
            value = initial_facts.get(fact_name)
            if fact_name == "battery_health" and value == "Poor":
                reasons.append(message)
            elif fact_name in {
                "battery_swollen",
                "screen_cracked",
                "screen_physically_damaged",
                "charging_port_damaged",
                "charging_port_loose",
                "overheating",
                "seller_misrepresented_device",
                "cosmetic_damage",
                "asking_price_high",
            } and value == "Yes":
                reasons.append(message)
            elif fact_name in negative_concern_facts and value == "No":
                reasons.append(message)
            elif fact_name in {
                "seller_reputation",
                "repair_quality",
                "parts_availability",
            } and value == "Poor":
                reasons.append(message)
            elif fact_name in {
                "device_functional",
                "software_updates_supported",
                "performance_suitable",
            } and value == "No":
                reasons.append(message)
            elif fact_name == "proof_of_purchase_available" and value == "No":
                reasons.append(message)
            elif value == "None" and fact_name == "return_policy":
                reasons.append(message)

        if initial_facts.get("touchscreen_responsive") == "No" and self.device_type == "Smartphone":
            reasons.append("The touchscreen is not responding correctly, which affects normal operation.")
        if initial_facts.get("charging_reliable") == "No":
            reasons.append("The device does not charge reliably, indicating a possible battery, cable, or charging-circuit fault.")
        if initial_facts.get("essential_component_functional") == "No":
            reasons.append("An essential component is not working, reducing the device's practical usability.")
        if initial_facts.get("imei_status") == "Blacklisted" and self.device_type == "Smartphone":
            reasons.append("A blacklisted IMEI indicates a serious identity or ownership risk; the device may be blocked.")
        if initial_facts.get("ownership_mismatch") == "Yes":
            reasons.append("The device identity does not match the provided documentation, so ownership requires verification.")
        if initial_facts.get("ownership_verified") == "No":
            reasons.append("Ownership is not verified, so the seller's right to sell the device is uncertain.")
        if initial_facts.get("ownership_information_sufficient") == "No":
            reasons.append("There is not enough ownership information to verify the seller's right to sell the device.")
        if initial_facts.get("account_lock_present") == "Yes":
            reasons.append("An account or activation lock may prevent the buyer from using the device.")
        if (
            isinstance(initial_facts.get("estimated_repair_expenses"), (int, float))
            and initial_facts["estimated_repair_expenses"] > 0
        ):
            reasons.append("Estimated repair expenses increase the device's effective purchase cost.")

        if final_facts.get("poor_financial_value") == "Yes":
            reasons.append(
                "The asking price plus estimated repairs is higher than the device's reasonable value."
            )
        if final_facts.get("critical_information_missing") == "Yes":
            reasons.append(
                "Important safety, ownership, condition, or price information is missing or unknown."
            )
        if recommendation == "Buy" and not reasons:
            reasons.append("The supplied condition, ownership, seller, and price checks passed.")
        if recommendation == "Buy with Caution" and not reasons:
            reasons.append("The detected concerns appear manageable but should be checked before payment.")
        if recommendation == "Uncertain" and not reasons:
            reasons.append("The available evidence is incomplete or inconclusive.")
        return reasons