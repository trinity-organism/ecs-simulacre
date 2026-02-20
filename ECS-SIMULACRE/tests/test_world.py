from ecs_simulacre.ecs.components import Goal, ProviderRoute, TraceLog
from ecs_simulacre.ecs.world import World


def test_world_entity_component_flow() -> None:
    world = World()
    entity = world.create_entity()

    world.add_component(entity, Goal(text="Test goal"))
    world.add_component(entity, ProviderRoute())
    world.add_component(entity, TraceLog())

    assert world.has_component(entity, Goal)
    assert entity in world.entities_with(Goal, ProviderRoute, TraceLog)
