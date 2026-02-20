from __future__ import annotations

from ecs_simulacre.cmf.models import EvidenceValidation


class EvidenceValidator:
    """Validate that claims are grounded in explicit sources."""

    def validate_claims(
        self,
        claims: list[dict[str, object]],
        *,
        allowed_sources: set[str] | None = None,
    ) -> EvidenceValidation:
        total = len(claims)
        grounded = 0
        missing: list[int] = []

        for idx, claim in enumerate(claims):
            raw_sources = claim.get("sources", [])
            sources = [str(item).strip() for item in raw_sources if str(item).strip()] if isinstance(raw_sources, list) else []
            if not sources:
                missing.append(idx)
                continue
            if allowed_sources is not None:
                if not any(src in allowed_sources for src in sources):
                    missing.append(idx)
                    continue
            grounded += 1

        rate = grounded / total if total else 1.0
        return EvidenceValidation(
            total_claims=total,
            grounded_claims=grounded,
            grounded_claim_rate=rate,
            missing_sources=missing,
        )

