from ecs_simulacre.cmf import FundamentalIntentTranslator


def test_translate_selects_differential_equations() -> None:
    text = (
        "Creer un simulacre d'epidemie avec equations differentielles. "
        "Utiliser beta et gamma pour simuler les infectes et retablis."
    )
    translator = FundamentalIntentTranslator()
    result = translator.translate(text)

    assert result.transition.formalism == "differential_equations"
    assert "beta" in result.ontology.parameters
    assert result.ontology.domain_hint == "epidemiology"


def test_translate_selects_stochastic_mode() -> None:
    text = "Simuler un marche financier stochastique avec probabilite et hasard."
    translator = FundamentalIntentTranslator()
    result = translator.translate(text)

    assert result.transition.transition_mode == "stochastic"
    assert result.ontology.domain_hint == "economy"


def test_to_wwwwhs_and_render_thesis() -> None:
    translator = FundamentalIntentTranslator()
    result = translator.translate("Creer un modele discret type Markov pour des etats sociaux.")
    frame = translator.to_wwwwhs(result, where="/Users/home")
    thesis = translator.render_algorithmic_thesis(result)

    assert frame.what
    assert frame.where == "/Users/home"
    assert "Algorithmic Thesis" in thesis


def test_feedback_detection_positive() -> None:
    translator = FundamentalIntentTranslator()
    result = translator.translate("Simuler une boucle de feedback positif dans un reseau social.")
    assert "positive" in result.transition.feedback_loops


def test_uncertainty_higher_for_short_generic_prompt() -> None:
    translator = FundamentalIntentTranslator()
    result = translator.translate("Fais un modele.")
    assert result.uncertainty_score >= 0.6


def test_neuroscience_short_seed_not_overblocked() -> None:
    translator = FundamentalIntentTranslator()
    result = translator.translate("Système limbique")
    assert result.ontology.domain_hint == "neuroscience"
    assert result.uncertainty_score <= 0.65
