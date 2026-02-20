# These 2026: Vers une cognition mathematique fonctionnelle pour ECS-SIMULACRE

Date de reference: 2026-02-17
Auteur operatoire: EGO (passerelle)
Contexte: orchestration TRINITY / MORPHEUS / ORACLE pour transformer une intention humaine en raisonnement mathematique executable, tracable et corrigible.

---

## Resume executif

Cette these pose un cadre de travail concret pour construire une cognition mathematique fonctionnelle (CMF) a partir d'une architecture composite multi-modeles.

Hypothese centrale:
Une cognition mathematique utile en production n'exige pas une "conscience" forte, mais 4 proprietes verifiables:
1. Representer formellement l'objectif.
2. Deriver des etapes de preuve/decision reproductibles.
3. Executer des actions sur un environnement reel sans perdre les contraintes.
4. Justifier chaque reponse par une trace d'evidence.

Conclusion operationnelle:
Le bon objectif n'est pas "imiter un esprit", mais "maximiser la boucle preuve -> action -> verification" avec une memoire explicite (graphe + journaux + artefacts).

---

## 1. Problematique scientifique

### 1.1 Question de recherche
Comment concevoir un systeme LLM composite qui:
- raisonne sur des problemes mathematiques/logiques,
- maintient sa coherence sur des sessions longues,
- evite la derive contextuelle,
- explique pourquoi il repond ce qu'il repond,
- et reste economiquement soutenable?

### 1.2 Limites du paradigme monolithique
Un seul modele "generaliste" expose 3 fragilites:
1. Saturation contextuelle: plus de tokens != meilleur raisonnement.
2. Opacite causale: justification parfois plausible mais non ancree.
3. Couplage faible entre planification, calcul et execution.

### 1.3 Definition de la CMF (Cognition mathematique fonctionnelle)
Dans ce projet, CMF = capacite du systeme a transformer une intention en:
- specification formelle,
- plan de resolution,
- resultats testes,
- decision argumentee,
- trace complete auditable.

Formellement:
CMF(t) = f(Intent_t, Contexte_t, Memoire_t, Outils_t) -> (Action_t, Preuve_t, Etat_{t+1})

---

## 2. Etat de l'art 2026 (sources primaires)

### 2.1 Long contexte: opportunite et pieges
- Gemini documente des fenetres longues (1M+ tokens) et un changement de paradigme "long context".
- Claude documente 200K standard, options longues (jusqu'a 1M selon conditions de tier) et gestion explicite de la fenetre.
- OpenAI documente GPT-5 / GPT-5.1 avec controle de raisonnement et usages agentiques/codage.

Implication:
Le long contexte est un levier, pas une garantie de qualite.

### 2.2 Le phenomene "Lost in the Middle"
Le papier TACL 2024 montre une courbe en U: les modeles recuperent mieux les infos placees en debut/fin qu'au milieu de grands contextes.

Implication:
L'architecture doit controler l'ordre, le reranking et la densite semantique, pas seulement "ajouter du texte".

### 2.3 Compression semantique moderne
- LLMLingua (EMNLP 2023): compression de prompts jusqu'a forts ratios.
- LLMLingua-2 (Findings ACL 2024): reformulation en classification de tokens bidirectionnelle, meilleure fidelite et latence.

Implication:
La compression devient un composant de production, pas un "hack".

### 2.4 Structuration d'instructions
- Anthropic recommande explicitement la structuration par balises XML pour separer instructions, contexte, exemples.
- OpenAI formalise la hierarchie d'instructions (Model Spec) et le role `developer` dans les APIs de generation.

Implication:
Le format d'entree devient un contrat de fiabilite.

### 2.5 Caching de contexte
- Google/Vertex detaille le cache implicite + explicite pour reduire couts/latence en reusant des prefixes stables.

Implication:
La performance economique depend autant du design de prompt que du modele.

### 2.6 Interoperabilite outils
- MCP (Model Context Protocol) specifie un protocole ouvert base JSON-RPC pour connecter modeles, outils et ressources.

Implication:
L'orchestration multi-CLI doit s'aligner sur un schema d'echange standard.

---

## 3. Architecture cible: EGO + TRINITY / MORPHEUS / ORACLE

## 3.1 Roles fonctionnels

### EGO (passerelle)
Responsabilite:
- capter l'intention de Neo,
- convertir en objectifs testables,
- router vers les 3 CLI,
- consolider les preuves,
- alerter sur risques et avancement.

### TRINITY (planification / alignement)
Responsabilite:
- decomposer le but en sous-objectifs,
- maintenir contraintes, priorites, garde-fous,
- arbitrer qualite/cout/latence.

### MORPHEUS (recherche / contextualisation)
Responsabilite:
- recuperer connaissance externe et interne,
- enrichir les chunks (contextual retrieval),
- proposer corpus de travail priorise.

### ORACLE (execution / code / tests)
Responsabilite:
- produire artefacts (code, scripts, patchs),
- executer tests,
- renvoyer resultats mesurables.

## 3.2 Synapses (canaux IPC)
1. Synapse intentionnelle: Neo -> EGO (objectif, contrainte, horizon).
2. Synapse planification: EGO <-> TRINITY (backlog, risques, acceptance criteria).
3. Synapse contextuelle: EGO <-> MORPHEUS (documents, evidence, citations).
4. Synapse motrice: EGO <-> ORACLE (actions terminal, code, verifications).
5. Synapse memorielle: tous <-> journal scientifique + graph memory.

## 3.3 Invariants d'architecture
1. Pas d'action sans objectif explicite.
2. Pas de conclusion sans evidence citee.
3. Pas de merge sans test ou justification d'absence de test.
4. Toute mission modifie la memoire scientifique (journal + registre).

---

## 4. Modele formel de cognition mathematique fonctionnelle

## 4.1 Objets d'etat
- I_t: intention utilisateur a l'instant t.
- C_t: contexte actif compile.
- M_t: memoire persistante (graphe + notes + artefacts).
- P_t: plan d'inference/action.
- E_t: evidence (sources, tests, mesures).
- D_t: decision finale.

## 4.2 Operateurs
- O_parse(I_t) -> objectif formel G_t
- O_retrieve(G_t, M_t) -> candidats K_t
- O_rank(K_t) -> K'_t (ordre de pertinence)
- O_compile(K'_t, contraintes) -> C_t* (prompt compile)
- O_reason(C_t*) -> hypotheses H_t
- O_verify(H_t, outils) -> E_t
- O_decide(H_t, E_t) -> D_t
- O_learn(D_t, E_t) -> M_{t+1}

## 4.3 Boucle CMF
1. Formaliser le but.
2. Construire un contexte utile minimal.
3. Produire hypotheses calculables.
4. Verifier par execution/tests.
5. Decider et expliquer.
6. Persister l'apprentissage.

## 4.4 Critere de fonctionnalite
Un cycle est valide si:
- Validite logique >= seuil alpha
- Reproductibilite >= seuil beta
- Cout <= budget B
- Latence <= L_max
- Traçabilite = complete

(Implementation: chaque seuil devient une metrique CI/CD.)

---

## 5. Compilateur de contexte 2026 (coeur technique)

## 5.1 Contrat de format: XML-Augmented Markdown
Template canonique:

```xml
<system_directives>
## role
...
## invariants
...
</system_directives>

<working_context>
### source_1
...
### source_2
...
</working_context>

<operational_constraints>
1. ...
2. ...
</operational_constraints>

<task_objective>
...
</task_objective>
```

Regles:
- Segregation forte des blocs.
- Markdown dense dans chaque bloc.
- Objectif final place en dernier (recence).

## 5.2 Mitigation "Lost in the Middle"
Pipeline impose:
1. Chunking semantique (pas arbitraire).
2. Contextual enrichment par chunk (50-100 tokens).
3. Retrieval hybride + reranking cross-encoder.
4. Placement spatial:
   - doc #1 en tete,
   - doc #2 en queue,
   - reste au milieu.

## 5.3 Compression non lineaire
Strategie par strates:
- Memoire immediate: 0-10%.
- Memoire episodique: 40-60%.
- Memoire longue: 80-90%.

Objectif: stabilite cognitive + cout controle.

## 5.4 Caching
- Prefixes stables pour cache implicite.
- Caches explicites TTL pour sessions longues.
- Hash deterministe des blocs invariants.

---

## 6. PRD minimal (v1) pour ECS-SIMULACRE

## 6.1 Modules obligatoires
1. `ingestion_tokenization`
2. `contextual_retrieval_enrichment`
3. `semantic_compression`
4. `context_compiler_xml_md`
5. `reasoning_router`
6. `evidence_validator`
7. `scientific_logger`

## 6.2 API interne
Input:
- intent
- constraints
- budget
- risk_level

Output:
- plan
- action list
- evidence pack
- decision
- next-step proposal

## 6.3 Metriques de controle
- `tokens_in`, `tokens_out`
- `compression_ratio`
- `ttft_ms`
- `total_latency_ms`
- `cost_usd`
- `retrieval_precision_at_k`
- `grounded_claim_rate`
- `test_pass_rate`

## 6.4 Definition of Done (DoD)
Une mission est "done" si:
1. artefact produit,
2. tests/evaluations executes,
3. preuves liees,
4. journal scientifique ecrit,
5. decision + limite explicitee.

---

## 7. Protocole experimental (2026)

### 7.1 Experience E1: Baseline monolithique
But: mesurer qualite/cout d'un agent unique sans compilation avancee.

### 7.2 Experience E2: Architecture EGO tri-CLI
But: mesurer gain en coherence et tracabilite.

### 7.3 Experience E3: + mitigation Lost-in-the-middle
But: mesurer gain retrieval/precision sur contextes longs.

### 7.4 Experience E4: + LLMLingua-2 non lineaire
But: mesurer trade-off qualite/cout/latence.

### 7.5 Experience E5: + caching explicite
But: mesurer economie en multi-tours prolonges.

## 7.6 Hypotheses testables
H1. E2 > E1 sur grounded_claim_rate.
H2. E3 > E2 sur retrieval_precision_at_k.
H3. E4 reduit cout >= 40% a qualite equivalente (+/- epsilon).
H4. E5 reduit latence mediane multi-tours >= 20%.

---

## 8. Gouvernance, limites et securite

1. Ne pas promettre de "conscience"; parler de capacite fonctionnelle mesurable.
2. Garder un mode "safe by default" pour toutes actions systeme sensibles.
3. Interdire malware/sabotage/exfiltration.
4. Ne pas presenter l'automatisation financiere comme revenu garanti.
5. Journaliser les decisions critiques et les echecs.

---

## 9. Feuille de route proposee

### Phase A (Semaine 1)
- Stabiliser role EGO et contrats inter-CLI.
- Finaliser schema de sortie commun (JSON evidence pack).

### Phase B (Semaine 2)
- Integrer compilateur XML+Markdown.
- Integrer pipeline retrieval + rerank.

### Phase C (Semaine 3)
- Integrer compression LLMLingua-2.
- Integrer instrumentation des metriques.

### Phase D (Semaine 4)
- Integrer caching + benchmarks comparatifs E1..E5.
- Publier rapport experimental v1.

---

## 10. Reponse courte a la question fondatrice

"Est-ce que cela peut donner un simulacre qui sait pourquoi il repond?"

Reponse scientifique:
- Oui, au sens operationnel, si la reponse est reliee a une chaine d'evidence et a une trace de decision auditables.
- Non, au sens philosophique fort de la conscience phenomenale.

La cible ECS-SIMULACRE doit donc etre:
- explicabilite causale,
- memoire persistante,
- coherence multi-tour,
- correction continue.

---

## 11. Addendum ACC (NEO_001)

Une nouvelle ressource strategique utilisateur a ete integree:
`docs/research_intake/ACC_RESOURCE_2026-02-17_NEO_001.md`.

Son apport principal pour cette these est un cadrage plus net de l'orchestration composite:
1. Renforcer le mapping MAP (Monitor/Actor/Predictor/Evaluator/TaskDecomposer/Orchestrator) dans le runtime.
2. Isoler les canaux de communication en couches:
   - agent-agent (A2A-like),
   - agent-outils (MCP-like),
   - evenements UI/execution (AG-UI-like).
3. Ajouter une politique de routage explicite par profil de service:
   - `FAST`, `BALANCED`, `CONSISTENCY_K2`.
4. Introduire un sentinel anti-cascade avant execution:
   - blocage si evidence insuffisante,
   - blocage si contraintes manquantes.
5. Renforcer la chaine de responsabilite:
   - `intent_id`, `handoff_id`, `decision_id`, `execution_id`, `evidence_ids`.

Important:
- Les principes d'architecture sont retenus.
- Les chiffres competitifs et benchmarks fournisseurs restent traites comme hypotheses a verifier localement avant d'etre promus en resultats.

---

## 12. Addendum Autopoiesis (NEO_002)

Une seconde ressource theorique utilisateur a ete integree:
`docs/research_intake/AUTOPOIESIS_RESOURCE_2026-02-17_NEO_002.md`.

Apports operationnels retenus:
1. Modeliser explicitement l'incertitude interne (`u_t`) dans la boucle de cognition.
2. Ajouter une inhibition top-down algorithmique avant execution (execution gate).
3. Imposer une passe de langage interne structuree (self-brief) pour convertir l'incertitude en decision explicable.
4. Renforcer la plasticite memoire via politiques explicites:
   - working state update,
   - episodic write,
   - long-term consolidation.
5. Introduire un sentinel de mis-evolution avec rollback vers snapshot stable.

Formalisation candidate:
- Transition:
  `(I_t, C_t, M_t, u_t) -> (A_t, E_t, M_{t+1}, u_{t+1})`
- Gate:
  `A_t = 0` si `u_t > tau` et `grounded_claim_rate < gamma`.

Cadre epistemique:
- Ces mecanismes visent une regulation fonctionnelle de l'agent.
- Ils ne constituent pas une preuve de conscience phenomenale.

---

## 13. Addendum Fundamental Translator (NEO_003)

La troisieme ressource utilisateur impose une couche d'entree explicite:
`docs/research_intake/TRANSLATOR_RESOURCE_2026-02-17_NEO_003.md`.

Apport architectural:
1. Inserer un traducteur fondamental entre input humain et boucle d'execution.
2. Sortie minimale du traducteur:
   - ontologie (variables d'etat + parametres),
   - formalisme (continu/discret/hybride),
   - transition (deterministe/stochastique/hybride),
   - feedback loops,
   - score d'incertitude.
3. Le traducteur devient precondition d'action autonome.
4. Les handoffs inter-agents sont produits au format WWWWWHS.

Implementation de reference:
- Module: `src/ecs_simulacre/cmf/intent_translator.py`
- CLI: `ecs-simulacre intent-translate --text \"...\"`
- These dediee: `docs/THESE_TRANSLATEUR_FONDAMENTAL_2026.md`

---

## References (sources primaires)

### OpenAI
- GPT-5 model docs: https://platform.openai.com/docs/models/gpt-5
- GPT-5.1 guide: https://platform.openai.com/docs/guides/gpt-5
- Text generation roles (`developer`): https://platform.openai.com/docs/guides/chat-completions
- Model Spec 2025-10-27 (hierarchie): https://model-spec.openai.com/2025-10-27.html

### Anthropic
- XML tags prompting: https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/use-xml-tags
- Context windows: https://docs.anthropic.com/en/docs/build-with-claude/context-windows
- MCP overview: https://docs.anthropic.com/en/docs/mcp
- Contextual Retrieval: https://www.anthropic.com/research/contextual-retrieval

### Google
- Gemini long context: https://ai.google.dev/gemini-api/docs/long-context
- Vertex context caching (implicit/explicit): https://cloud.google.com/blog/products/ai-machine-learning/vertex-ai-context-caching
- Context cache API details: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/context-cache/context-cache-for-tuned-gemini

### Protocols / Papers
- MCP specification (2025-11-25): https://modelcontextprotocol.io/specification/2025-11-25/basic
- MCP transports (JSON-RPC): https://modelcontextprotocol.io/docs/concepts/transports
- Lost in the Middle (TACL 2024): https://direct.mit.edu/tacl/article/doi/10.1162/tacl_a_00638/119630/Lost-in-the-Middle-How-Language-Models-Use-Long
- LLMLingua (EMNLP 2023): https://aclanthology.org/2023.emnlp-main.825/
- LLMLingua-2 (Findings ACL 2024): https://aclanthology.org/2024.findings-acl.57/
- LongLLMLingua (arXiv): https://arxiv.org/abs/2310.06839
