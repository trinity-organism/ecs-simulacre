import pytest

from ecs_simulacre.cmf import WWWWWHSFrame
from ecs_simulacre.pipeline import render_ego_contract


@pytest.fixture
def frame() -> WWWWWHSFrame:
    return WWWWWHSFrame(
        who="EGO",
        what="Stabilize CMF modules",
        why="Mission delivery",
        where="/Users/home/ECS-SIMULACRE",
        when="now",
        how="WWWWWHS contract",
        safety="no destructive actions",
    )


@pytest.mark.parametrize("target", ["trinity", "morpheus", "oracle"])
def test_render_ego_contract_targets(frame: WWWWWHSFrame, target: str) -> None:
    payload = render_ego_contract(
        target=target,
        frame=frame,
        objective="Deliver objective",
        constraints=["Keep traceability"],
        evidence=["Source A"],
    )

    assert "WWWWWHS" in payload
    assert "Deliver objective" in payload
    assert "Keep traceability" in payload
    assert "Source A" in payload
    assert "NEO Alignment Contract (active)" in payload
    assert "Alignment Estimated (real):" in payload
    assert "Simulated 3% Alignment:" in payload


def test_render_ego_contract_invalid_target(frame: WWWWWHSFrame) -> None:
    with pytest.raises(ValueError):
        render_ego_contract(target="smith", frame=frame, objective="x")
