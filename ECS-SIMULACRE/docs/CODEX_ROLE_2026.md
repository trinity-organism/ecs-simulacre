# CODEX ROLE 2026 - Universal LLM Context Translator

Ce document operationalise le rapport d'architecture fourni par Neo.

## 1) Paradigme
Le traducteur est un compilateur de contexte, pas un simple reformulateur.
Il optimise utilite/token, robustesse de recuperation et cout.

## 2) Contrat de format
Output canonique = XML-Augmented Markdown

Template cible:

```xml
<system_directives>
## Role
...
## Safety
...
</system_directives>

<working_context>
### Source A
...
### Source B
...
</working_context>

<operational_constraints>
1. ...
2. ...
</operational_constraints>

<task_objective>
Question utilisateur finale
</task_objective>
```

## 3) Compression
Stack cible: LLMLingua-2 (classification token bidirectionnelle)

Strategie de decay:
- immediate memory: no/low compression
- episodic memory: medium compression
- long-term traces: high compression

## 4) Lost in the middle mitigation
- contextual retrieval par chunk
- rerank cross-encoder
- reordering par pertinence
- question finale en dernier

## 5) Flow Engineering
Pipeline multi-noeuds recommande:
- Node A (fast): ingestion/categorisation
- Node B (reasoning): planification profonde
- Node C (execution): rendu structure + validation schema

## 6) Caching
- Prefixes stables deterministes
- cache implicite quand fournisseur le permet
- cache explicite (TTL + references) pour sessions longues

## 7) Metrics minimales
- tokens_in / tokens_out
- compression_ratio
- latency_total
- time_to_first_token
- retrieval_hit_quality

## 8) PRD checklist
- [ ] module tokenizer (o200k_base si GPT-5 family)
- [ ] module contextual chunk enrich
- [ ] module compressor LLMLingua-2
- [ ] module formatter XML+Markdown
- [ ] module router reasoning/caching
- [ ] tests unitaires + integration
