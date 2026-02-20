from collections import defaultdict
from typing import Any


class World:
    def __init__(self) -> None:
        self._next_entity = 1
        self._components: dict[type, dict[int, Any]] = defaultdict(dict)

    def create_entity(self) -> int:
        entity = self._next_entity
        self._next_entity += 1
        return entity

    def add_component(self, entity: int, component: Any) -> None:
        self._components[type(component)][entity] = component

    def get_component(self, entity: int, component_type: type):
        return self._components.get(component_type, {}).get(entity)

    def has_component(self, entity: int, component_type: type) -> bool:
        return entity in self._components.get(component_type, {})

    def entities_with(self, *component_types: type) -> list[int]:
        if not component_types:
            return []
        candidate_sets = [set(self._components.get(ct, {}).keys()) for ct in component_types]
        if not candidate_sets:
            return []
        entity_ids = set.intersection(*candidate_sets)
        return sorted(entity_ids)

    def snapshot(self, entity: int) -> dict[str, Any]:
        out: dict[str, Any] = {"entity": entity}
        for component_type, bucket in self._components.items():
            if entity in bucket:
                out[component_type.__name__] = bucket[entity]
        return out
