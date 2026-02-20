from __future__ import annotations

import re
from dataclasses import dataclass

from ecs_simulacre.cmf.models import WWWWWHSFrame


@dataclass(frozen=True)
class BDIState:
    beliefs: list[str]
    desires: list[str]
    intentions: list[str]


@dataclass(frozen=True)
class SimulacreOntology:
    state_variables: list[str]
    parameters: list[str]
    outputs: list[str]
    domain_hint: str


@dataclass(frozen=True)
class TransitionDesign:
    formalism: str
    transition_mode: str
    equation_template: str
    feedback_loops: list[str]


@dataclass(frozen=True)
class IntentTranslation:
    raw_input: str
    normalized_input: str
    objective: str
    ontology: SimulacreOntology
    bdi: BDIState
    transition: TransitionDesign
    uncertainty_score: float
    notes: list[str]


class FundamentalIntentTranslator:
    """Translate raw human intent into a simulacre-oriented algorithmic spec."""

    _STATE_TERMS = (
        "position",
        "temperature",
        "humeur",
        "stock",
        "population",
        "infect",
        "sain",
        "retabli",
        "capital",
        "prix",
        "volatilite",
        "agent",
        "etat",
        "signal",
        "incertitude",
        "amygdale",
        "hippocampe",
        "cortex",
        "limbique",
    )
    _PARAM_TERMS = (
        "beta",
        "gamma",
        "taux",
        "rate",
        "seuil",
        "gravite",
        "probabilite",
        "probability",
        "friction",
        "vitesse",
        "latence",
        "cout",
    )

    def translate(self, user_input: str) -> IntentTranslation:
        normalized = self._normalize(user_input)
        objective = self._extract_objective(normalized)
        ontology = self._build_ontology(normalized)
        transition = self._build_transition(normalized)
        bdi = self._build_bdi(normalized, objective, ontology)
        uncertainty = self._estimate_uncertainty(ontology, transition, normalized)
        notes = self._build_notes(ontology, transition, uncertainty)

        return IntentTranslation(
            raw_input=user_input,
            normalized_input=normalized,
            objective=objective,
            ontology=ontology,
            bdi=bdi,
            transition=transition,
            uncertainty_score=uncertainty,
            notes=notes,
        )

    def to_wwwwhs(
        self,
        translation: IntentTranslation,
        *,
        who: str = "EGO orchestrator for Neo",
        where: str = "/Users/home/ECS-SIMULACRE",
        when: str = "now",
        safety: str = "no unsafe or destructive action",
    ) -> WWWWWHSFrame:
        what = translation.objective
        why = "Convert human intent to a testable simulacre specification"
        how = (
            "ontology extraction -> formalism selection -> transition law design -> "
            "feedback analysis -> executable constraints"
        )
        return WWWWWHSFrame(
            who=who,
            what=what,
            why=why,
            where=where,
            when=when,
            how=how,
            safety=safety,
        )

    def render_algorithmic_thesis(self, translation: IntentTranslation) -> str:
        ontology = translation.ontology
        transition = translation.transition
        lines = [
            "# Algorithmic Thesis - Fundamental Intent Translator",
            "",
            "## Objective",
            translation.objective,
            "",
            "## Ontology",
            f"- Domain hint: {ontology.domain_hint}",
            f"- State variables: {', '.join(ontology.state_variables)}",
            f"- Parameters: {', '.join(ontology.parameters)}",
            f"- Outputs: {', '.join(ontology.outputs)}",
            "",
            "## Transition Design",
            f"- Formalism: {transition.formalism}",
            f"- Mode: {transition.transition_mode}",
            f"- Template: {transition.equation_template}",
            f"- Feedback loops: {', '.join(transition.feedback_loops)}",
            "",
            "## Control",
            f"- Uncertainty score: {translation.uncertainty_score:.2f}",
            "- If uncertainty is high, request more ontology details before execution.",
            "",
            "## BDI Mapping",
            f"- Beliefs: {', '.join(translation.bdi.beliefs)}",
            f"- Desires: {', '.join(translation.bdi.desires)}",
            f"- Intentions: {', '.join(translation.bdi.intentions)}",
            "",
        ]
        return "\n".join(lines)

    @staticmethod
    def _normalize(value: str) -> str:
        return re.sub(r"\s+", " ", value).strip()

    @staticmethod
    def _extract_objective(text: str) -> str:
        if not text:
            return "Define simulacre objective"
        for separator in (".", "?", "!"):
            idx = text.find(separator)
            if idx > 20:
                return text[: idx + 1].strip()
        return text[:180].strip()

    def _build_ontology(self, text: str) -> SimulacreOntology:
        lower = text.lower()
        state_vars = self._detect_terms(lower, self._STATE_TERMS)
        params = self._detect_terms(lower, self._PARAM_TERMS)

        if not state_vars:
            state_vars = ["state_primary", "state_secondary", "state_context"]
        if not params:
            params = ["alpha", "beta", "noise"]

        domain_hint = self._infer_domain(lower)
        outputs = ["next_state", "stability_score", "risk_score"]
        return SimulacreOntology(
            state_variables=state_vars,
            parameters=params,
            outputs=outputs,
            domain_hint=domain_hint,
        )

    @staticmethod
    def _detect_terms(lower: str, terms: tuple[str, ...]) -> list[str]:
        found: list[str] = []
        for term in terms:
            if term in lower:
                token = re.sub(r"[^a-z0-9_]", "_", term)
                if token not in found:
                    found.append(token)
        return found

    @staticmethod
    def _infer_domain(lower: str) -> str:
        if any(term in lower for term in ("amygdale", "hippocampe", "cortex", "limbique", "neuro")):
            return "neuroscience"
        if any(term in lower for term in ("epidem", "infect", "sir", "virus", "sain")):
            return "epidemiology"
        if any(term in lower for term in ("bourse", "marche", "capital", "prix", "finance")):
            return "economy"
        if any(term in lower for term in ("foule", "reseau social", "rumeur", "agent")):
            return "social_system"
        if any(term in lower for term in ("temperature", "gravite", "physique", "energie")):
            return "physical_system"
        return "general_simulacre"

    def _build_transition(self, text: str) -> TransitionDesign:
        lower = text.lower()
        formalism = "hybrid_state_space"
        if any(
            term in lower
            for term in (
                "equation differentielle",
                "equations differentielles",
                "differentielle",
                "differentielles",
                "continu",
                "derivee",
                "lotka",
                "sir",
            )
        ):
            formalism = "differential_equations"
        elif any(term in lower for term in ("markov", "chaine", "etat discret")):
            formalism = "markov_chain"
        elif any(term in lower for term in ("automate cellulaire", "jeu de la vie", "grille")):
            formalism = "cellular_automata"

        transition_mode = "hybrid"
        if any(term in lower for term in ("deterministe", "toujours le meme")):
            transition_mode = "deterministic"
        if any(term in lower for term in ("stochastique", "aleatoire", "probabilite", "hasard")):
            transition_mode = "stochastic"

        equation_template = self._template_for(formalism, transition_mode)
        feedback_loops = self._detect_feedback(lower)
        return TransitionDesign(
            formalism=formalism,
            transition_mode=transition_mode,
            equation_template=equation_template,
            feedback_loops=feedback_loops,
        )

    @staticmethod
    def _template_for(formalism: str, mode: str) -> str:
        if formalism == "differential_equations":
            if mode == "stochastic":
                return "dX/dt = F(X, theta) + sigma * epsilon_t"
            return "dX/dt = F(X, theta)"
        if formalism == "markov_chain":
            return "P(X_{t+1}=j | X_t=i) = T_ij(theta)"
        if formalism == "cellular_automata":
            return "cell_{t+1} = rule(neighborhood_t, theta)"
        return "X_{t+1} = F(X_t, theta, noise_t)"

    @staticmethod
    def _detect_feedback(lower: str) -> list[str]:
        loops: list[str] = []
        if any(term in lower for term in ("positive", "positif", "amplifie", "amplification")):
            loops.append("positive")
        if any(term in lower for term in ("negative", "negatif", "stabilise", "thermostat")):
            loops.append("negative")
        if not loops:
            loops = ["negative"]
        return loops

    @staticmethod
    def _build_bdi(text: str, objective: str, ontology: SimulacreOntology) -> BDIState:
        beliefs = [
            f"Domain is {ontology.domain_hint}",
            f"System has {len(ontology.state_variables)} state variables",
        ]
        desires = [objective]
        intentions = []
        verbs = ("creer", "simuler", "predire", "optimiser", "reguler", "comprendre")
        for verb in verbs:
            if verb in text.lower():
                intentions.append(verb)
        if not intentions:
            intentions = ["formalize", "simulate", "validate"]
        return BDIState(beliefs=beliefs, desires=desires, intentions=intentions)

    @staticmethod
    def _estimate_uncertainty(ontology: SimulacreOntology, transition: TransitionDesign, text: str) -> float:
        score = 0.25
        words = re.findall(r"[A-Za-z0-9_]+", text)
        if len(words) < 8:
            score += 0.15
        if "?" in text:
            score += 0.1
        if ontology.domain_hint == "general_simulacre":
            score += 0.2
        if len(ontology.state_variables) < 2:
            score += 0.1
        if len(ontology.parameters) < 2:
            score += 0.2
        if transition.formalism == "hybrid_state_space":
            score += 0.15
        return min(1.0, round(score, 3))

    @staticmethod
    def _build_notes(ontology: SimulacreOntology, transition: TransitionDesign, uncertainty: float) -> list[str]:
        notes = [
            f"Formalism selected: {transition.formalism}",
            f"Transition mode: {transition.transition_mode}",
            f"Feedback loops: {', '.join(transition.feedback_loops)}",
            f"Domain hint: {ontology.domain_hint}",
        ]
        if uncertainty >= 0.6:
            notes.append("High uncertainty: request more constraints and observables before execution.")
        else:
            notes.append("Uncertainty acceptable for dry-run simulation.")
        return notes
