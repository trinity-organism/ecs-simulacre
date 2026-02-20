"""Intent translation endpoint."""

from __future__ import annotations

import asyncio
from dataclasses import asdict

from fastapi import APIRouter, Depends, HTTPException

from ecs_simulacre.api.deps import get_engine
from ecs_simulacre.api.schemas import IntentRequest, IntentResponse

router = APIRouter(prefix="/api/intent", tags=["intent"])


@router.post("/translate", response_model=IntentResponse)
async def translate_intent(body: IntentRequest, engine=Depends(get_engine)) -> IntentResponse:
    try:
        translation = await asyncio.to_thread(engine.intent_translator.translate, body.text)
        frame = engine.intent_translator.to_wwwwhs(translation)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    return IntentResponse(
        objective=translation.objective,
        domain_hint=translation.ontology.domain_hint,
        formalism=translation.transition.formalism,
        transition_mode=translation.transition.transition_mode,
        uncertainty_score=translation.uncertainty_score,
        wwwwwhs=asdict(frame),
        notes=list(translation.notes),
    )
