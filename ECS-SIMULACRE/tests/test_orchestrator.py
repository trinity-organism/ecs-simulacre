from ecs_simulacre.app import SimulacreEngine
from ecs_simulacre.ecs.components import StructuredKnowledge


def test_derive_neighbors_excludes_current_and_limits_breadth() -> None:
    knowledge = StructuredKnowledge(
        nodes=[
            {"id": "SYSTEME_LIMBIQUE"},
            {"id": "AMYGDALE"},
            {"id": "HIPPOCAMPE"},
            {"id": "CORTEX_PREFRONTAL"},
        ],
        edges=[],
    )
    out = SimulacreEngine._derive_neighbors(knowledge, current_id="SYSTEME_LIMBIQUE", breadth=2)
    assert out == ["AMYGDALE", "HIPPOCAMPE"]
