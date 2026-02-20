# Mission 1 - NEO404 Persona Pack

## But
Transformer le corpus brut NEO404 en un persona exploitable pour Trinity/Morpheus,
avec style fort mais garde-fous explicites.

## Livrables
- `neo404_corpus_raw.md` : corpus brut source.
- `neo404_manifest.md` : style-guide + lois + limites.
- `neo404_prompt_system.txt` : prompt système final.
- `neo404_prompt_runtime.txt` : prompt runtime court (session).

## Ordre d'execution
1. Coller le corpus dans `neo404_corpus_raw.md`.
2. Donner `PROMPT_MORPHEUS.md` à Morpheus (Gemini) pour extraction structurée.
3. Donner `PROMPT_TRINITY.md` à Trinity (Claude/Codex) pour générer les 3 livrables.
4. Valider sur 5 prompts tests contradictoires.

## Règles
- Conserver le style brut, direct, poétique-tech.
- Interdire incitations à violence, haine ciblée, autodestruction.
- Favoriser vérité factuelle, responsabilité, traçabilité.
