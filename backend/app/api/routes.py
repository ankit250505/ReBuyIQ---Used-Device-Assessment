"""HTTP routes for the ReBuyIQ expert system."""

from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, Query

from ..database import AssessmentRepository
from ..engine.inference_engine import InferenceEngine
from ..engine.working_memory import WorkingMemory
from ..knowledge.knowledge_base import get_all_facts
from ..knowledge.rules import get_all_rules
from ..schemas import AssessmentRequest, AssessmentResponse, AssessmentSummary


router = APIRouter(prefix="/api")
repository = AssessmentRepository()


@router.get("/health")
def health_check() -> Dict[str, str]:
    """Return service health information."""

    return {"status": "ok", "service": "ReBuyIQ"}


@router.get("/knowledge/facts")
def list_knowledge_facts() -> List[Dict[str, Any]]:
    """Return the domain knowledge facts used by the system."""

    return get_all_facts()


@router.get("/knowledge/rules")
def list_production_rules() -> List[Dict[str, Any]]:
    """Return the production rules used by the inference engine."""

    return get_all_rules()


@router.post("/assessments", response_model=AssessmentResponse)
def create_assessment(request: AssessmentRequest) -> AssessmentResponse:
    """Evaluate and persist one smartphone or laptop assessment."""

    memory = WorkingMemory()
    for name, value in request.facts.items():
        memory.set_fact(name, value)

    result = InferenceEngine(memory, device_type=request.device_type).infer()
    stored = repository.create(request.device_type, request.facts, result)
    return AssessmentResponse(**stored)


@router.get("/assessments", response_model=List[AssessmentSummary])
def list_assessments(
    limit: int = Query(default=20, ge=1, le=100),
) -> List[AssessmentSummary]:
    """Return recent assessment summaries."""

    return [AssessmentSummary(**item) for item in repository.list(limit)]


@router.get("/assessments/{assessment_id}", response_model=AssessmentResponse)
def get_assessment(assessment_id: int) -> AssessmentResponse:
    """Return a previously stored assessment result."""

    assessment = repository.get(assessment_id)
    if assessment is None:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    return AssessmentResponse(**assessment)