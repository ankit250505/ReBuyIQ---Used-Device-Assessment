"""Production rules defined by the ReBuyIQ expert-system design."""

from typing import List, Optional, TypedDict


class Rule(TypedDict):
    """A production rule evaluated against working memory."""

    id: str
    name: str
    conditions: List[str]
    conclusion: str
    priority: int
    category: str


# These rules operationalize facts that the knowledge base limits to smartphones.
DEVICE_SPECIFIC_RULES = {
    "R2": "Smartphone",
    "R30": "Smartphone",
}


RULES: List[Rule] = [
    # Initial Risk Detection Rules (R1-R10)
    {
        "id": "R1",
        "name": "Screen Damage Detection",
        "conditions": ["screen_cracked == 'Yes' or screen_physically_damaged == 'Yes'"],
        "conclusion": "screen_damage_detected == 'Yes'",
        "priority": 10,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R2",
        "name": "Touchscreen Problem Detection",
        "conditions": ["touchscreen_responsive == 'No'"],
        "conclusion": "touchscreen_issue_detected == 'Yes'",
        "priority": 10,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R3",
        "name": "Liquid Damage Detection",
        "conditions": ["liquid_damage == 'Yes'"],
        "conclusion": "liquid_damage_detected == 'Yes'",
        "priority": 10,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R4",
        "name": "Charging Port Problem Detection",
        "conditions": ["charging_port_damaged == 'Yes' or charging_port_loose == 'Yes'"],
        "conclusion": "charging_port_issue == 'Yes'",
        "priority": 10,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R5",
        "name": "Cosmetic Damage Detection",
        "conditions": ["cosmetic_damage == 'Yes'"],
        "conclusion": "cosmetic_damage_detected == 'Yes'",
        "priority": 10,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R6",
        "name": "Battery Safety Detection",
        "conditions": ["battery_swollen == 'Yes'"],
        "conclusion": "battery_safety_risk == 'Yes'",
        "priority": 60,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R7",
        "name": "Overheating Detection",
        "conditions": ["overheating == 'Yes'"],
        "conclusion": "overheating_detected == 'Yes'",
        "priority": 12,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R8",
        "name": "Poor Battery Health Detection",
        "conditions": ["battery_health == 'Poor'"],
        "conclusion": "poor_battery_health == 'Yes'",
        "priority": 12,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R9",
        "name": "Charging Reliability Detection",
        "conditions": ["charging_reliable == 'No'"],
        "conclusion": "charging_reliability_issue == 'Yes'",
        "priority": 12,
        "category": "Initial Risk Detection",
    },
    {
        "id": "R10",
        "name": "Essential Component Failure Detection",
        "conditions": [
            (
                "device_functional == 'No' or "
                "essential_component_functional == 'No' or "
                "performance_suitable == 'No'"
            )
        ],
        "conclusion": "component_failure_detected == 'Yes'",
        "priority": 12,
        "category": "Initial Risk Detection",
    },

    # Combined Risk Detection Rules (R11-R20)
    {
        "id": "R11",
        "name": "Major Physical Damage",
        "conditions": [
            "screen_damage_detected == 'Yes' or liquid_damage_detected == 'Yes'"
        ],
        "conclusion": "major_physical_risk == 'Yes'",
        "priority": 30,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R12",
        "name": "Multiple Hardware Problems",
        "conditions": ["hardware_problem_count >= 2"],
        "conclusion": "multiple_hardware_risks == 'Yes'",
        "priority": 30,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R13",
        "name": "Battery and Heating Risk",
        "conditions": [
            "poor_battery_health == 'Yes'",
            "overheating_detected == 'Yes'",
        ],
        "conclusion": "combined_battery_risk == 'Yes'",
        "priority": 35,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R14",
        "name": "Charging System Risk",
        "conditions": [
            "charging_port_issue == 'Yes'",
            "charging_reliability_issue == 'Yes'",
        ],
        "conclusion": "charging_system_risk == 'Yes'",
        "priority": 35,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R15",
        "name": "Essential Functionality Risk",
        "conditions": ["component_failure_detected == 'Yes'"],
        "conclusion": "essential_functionality_risk == 'Yes'",
        "priority": 30,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R16",
        "name": "Device Reliability Concern",
        "conditions": ["technical_or_physical_risk_count >= 2"],
        "conclusion": "device_reliability_concern == 'Yes'",
        "priority": 30,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R17",
        "name": "Repair Requirement",
        "conditions": ["defect_requires_repair == 'Yes'"],
        "conclusion": "repair_required == 'Yes'",
        "priority": 25,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R18",
        "name": "High Repair Concern",
        "conditions": [
            "major_physical_risk == 'Yes' or multiple_hardware_risks == 'Yes'",
            "repair_required == 'Yes'",
        ],
        "conclusion": "high_repair_concern == 'Yes'",
        "priority": 40,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R19",
        "name": "Cosmetic-Only Concern",
        "conditions": [
            "cosmetic_damage_detected == 'Yes'",
            "major_physical_risk == 'No'",
            "device_reliability_concern == 'No'",
        ],
        "conclusion": "cosmetic_only_concern == 'Yes'",
        "priority": 20,
        "category": "Combined Risk Detection",
    },
    {
        "id": "R20",
        "name": "Overall Device Condition Concern",
        "conditions": [
            (
                "major_physical_risk == 'Yes' or "
                "essential_functionality_risk == 'Yes' or "
                "device_reliability_concern == 'Yes'"
            )
        ],
        "conclusion": "overall_condition_concern == 'Yes'",
        "priority": 45,
        "category": "Combined Risk Detection",
    },

    # Financial and Seller Evaluation Rules (R21-R28)
    {
        "id": "R21",
        "name": "Overpriced Device Detection",
        "conditions": ["asking_price_high == 'Yes'"],
        "conclusion": "overpriced_device == 'Yes'",
        "priority": 20,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R22",
        "name": "Repair Cost Evaluation",
        "conditions": [
            "estimated_repair_expenses > 0 or parts_availability == 'Poor'"
        ],
        "conclusion": "repair_cost_present == 'Yes'",
        "priority": 20,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R23",
        "name": "Effective Cost Calculation",
        "conditions": [
            "asking_price_available == 'Yes'",
            "estimated_repair_expenses_available == 'Yes'",
            "asking_price >= 0",
            "estimated_repair_expenses >= 0",
        ],
        "conclusion": "total_effective_cost = asking_price + estimated_repair_expenses",
        "priority": 25,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R24",
        "name": "Poor Financial Value Detection",
        "conditions": [
            "total_effective_cost > reasonable_device_value",
        ],
        "conclusion": "poor_financial_value == 'Yes'",
        "priority": 25,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R25",
        "name": "Seller Inspection Refusal",
        "conditions": ["seller_allows_inspection == 'No'"],
        "conclusion": "seller_inspection_warning == 'Yes'",
        "priority": 22,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R26",
        "name": "Seller Misrepresentation",
        "conditions": [
            "seller_misrepresented_device == 'Yes' or seller_reputation == 'Poor'"
        ],
        "conclusion": "seller_misrepresentation_warning == 'Yes'",
        "priority": 30,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R27",
        "name": "Repair History Concern",
        "conditions": [
            (
                "repair_history_disclosed == 'No' or "
                "replacement_component_quality_known == 'No' or "
                "repair_quality == 'Poor'"
            )
        ],
        "conclusion": "repair_history_concern == 'Yes'",
        "priority": 25,
        "category": "Financial and Seller Evaluation",
    },
    {
        "id": "R28",
        "name": "Warranty and Documentation Evaluation",
        "conditions": [
            (
                "warranty_documentation_available == 'No' or "
                "purchase_documentation_available == 'No' or "
                "proof_of_purchase_available == 'No' or "
                "return_policy == 'None'"
            )
        ],
        "conclusion": "documentation_or_warranty_concern == 'Yes'",
        "priority": 20,
        "category": "Financial and Seller Evaluation",
    },

    # Safety and Ownership Decision Rules (R29-R32)
    {
        "id": "R29",
        "name": "Battery Safety Alert",
        "conditions": ["battery_safety_risk == 'Yes'"],
        "conclusion": "safety_alert == 'Yes'",
        "priority": 90,
        "category": "Safety and Ownership Decision",
    },
    {
        "id": "R30",
        "name": "Blacklisted IMEI Detection",
        "conditions": ["imei_status == 'Blacklisted'"],
        "conclusion": "ownership_identity_critical_risk == 'Yes'",
        "priority": 92,
        "category": "Safety and Ownership Decision",
    },
    {
        "id": "R31",
        "name": "Ownership Verification Warning",
        "conditions": [
            (
                "ownership_mismatch == 'Yes' or "
                "ownership_verified == 'No' or "
                "ownership_information_sufficient == 'No' or "
                "account_lock_present == 'Yes'"
            )
        ],
        "conclusion": "ownership_verification_warning == 'Yes'",
        "priority": 80,
        "category": "Safety and Ownership Decision",
    },
    {
        "id": "R32",
        "name": "Critical Purchase Restriction",
        "conditions": [
            (
                "safety_alert == 'Yes' or "
                "ownership_identity_critical_risk == 'Yes' or "
                "ownership_mismatch == 'Yes' or "
                "account_lock_present == 'Yes'"
            )
        ],
        "conclusion": "purchase_restriction == 'Yes'",
        "priority": 95,
        "category": "Safety and Ownership Decision",
    },

    # Final Recommendation Rules (R33-R38)
    {
        "id": "R33",
        "name": "Avoid Recommendation",
        "conditions": [
            (
                "safety_alert == 'Yes' or "
                "ownership_identity_critical_risk == 'Yes' or "
                "overall_condition_concern == 'Yes' or "
                "high_repair_concern == 'Yes' or "
                "purchase_restriction == 'Yes'"
            )
        ],
        "conclusion": "recommendation == 'Avoid'",
        "priority": 100,
        "category": "Final Recommendation",
    },
    {
        "id": "R34",
        "name": "Insufficient Information Recommendation",
        "conditions": [
            "purchase_restriction == 'No'",
            "critical_information_missing == 'Yes'",
        ],
        "conclusion": "recommendation == 'Insufficient Information'",
        "priority": 99,
        "category": "Final Recommendation",
    },
    {
        "id": "R35",
        "name": "Negotiate Recommendation",
        "conditions": [
            "purchase_restriction == 'No'",
            "critical_information_missing == 'No'",
            "overpriced_device == 'Yes' or poor_financial_value == 'Yes'",
        ],
        "conclusion": "recommendation == 'Negotiate'",
        "priority": 98,
        "category": "Final Recommendation",
    },
    {
        "id": "R36",
        "name": "Buy with Caution Recommendation",
        "conditions": [
            "purchase_restriction == 'No'",
            "critical_information_missing == 'No'",
            (
                "cosmetic_only_concern == 'Yes' or "
                "documentation_or_warranty_concern == 'Yes' or "
                "repair_history_concern == 'Yes' or "
                "seller_inspection_warning == 'Yes' or "
                "poor_battery_health == 'Yes' or "
                "overheating_detected == 'Yes' or "
                "software_updates_supported == 'No' or "
                "charging_port_issue == 'Yes' or "
                "charging_reliability_issue == 'Yes'"
            ),
        ],
        "conclusion": "recommendation == 'Buy with Caution'",
        "priority": 97,
        "category": "Final Recommendation",
    },
    {
        "id": "R37",
        "name": "Buy Recommendation",
        "conditions": [
            "purchase_restriction == 'No'",
            "critical_information_missing == 'No'",
            "device_functional == 'Yes'",
            "ownership_verified == 'Yes'",
            "seller_allows_inspection == 'Yes'",
            "asking_price_high == 'No'",
            "overall_condition_concern == 'No'",
        ],
        "conclusion": "recommendation == 'Buy'",
        "priority": 96,
        "category": "Final Recommendation",
    },
    {
        "id": "R38",
        "name": "Default Uncertain Assessment",
        "conditions": ["assessment_status == 'Undetermined'"],
        "conclusion": "recommendation == 'Insufficient Information'",
        "priority": 95,
        "category": "Final Recommendation",
    },
]


def get_rule_by_id(rule_id: str) -> Optional[Rule]:
    """Return the rule identified by ``rule_id``, or ``None`` if absent."""

    return next((rule for rule in RULES if rule["id"] == rule_id), None)


def get_rules_by_category(category: str) -> List[Rule]:
    """Return all rules in the requested rule category."""

    return [rule for rule in RULES if rule["category"] == category]


def get_all_rules() -> List[Rule]:
    """Return a shallow copy of the complete production-rule collection."""

    return RULES.copy()
