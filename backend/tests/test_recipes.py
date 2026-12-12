"""Page-type recipe detection and prompt fragments."""

from app.recipes import RECIPES, detect_recipe, recipe_fragment


def test_recipe_ids_are_stable():
    assert [recipe.id for recipe in RECIPES] == [
        'auth',
        'dashboard',
        'ecommerce',
        'pricing',
        'editorial',
        'landing',
    ]


def test_detects_landing_in_english():
    assert detect_recipe('Landing page for a coffee roastery').id == 'landing'


def test_detects_landing_in_russian():
    assert detect_recipe('Лендинг для HR-сервиса').id == 'landing'


def test_detects_dashboard_in_russian():
    assert detect_recipe('Дашборд аналитики продаж').id == 'dashboard'


def test_detects_auth_in_english():
    assert detect_recipe('Sign up form for a design tool').id == 'auth'


def test_detects_pricing_before_landing():
    assert detect_recipe('Pricing page for a SaaS product').id == 'pricing'


def test_detects_dashboard_before_landing():
    assert detect_recipe('Landing page for a SaaS analytics dashboard').id == 'dashboard'


def test_detects_ecommerce():
    assert detect_recipe('Product page for a ceramic mug').id == 'ecommerce'


def test_detects_editorial():
    assert detect_recipe('Portfolio for a photographer').id == 'editorial'


def test_ascii_keywords_use_word_boundaries():
    # "author" must not trigger the auth recipe, "restore" must not trigger
    # the ecommerce recipe.
    assert detect_recipe('Portfolio for an author').id == 'editorial'
    assert detect_recipe('Restore project history') is None


def test_unknown_prompt_falls_back_to_the_generic_recipe():
    assert detect_recipe('Poster for a jazz concert') is None
    fragment = recipe_fragment('Poster for a jazz concert')
    assert 'PAGE RECIPE' in fragment
    assert 'Page type: content page.' in fragment


def test_recipe_fragment_includes_the_information_architecture():
    fragment = recipe_fragment('Дашборд аналитики')
    assert 'Page type: application dashboard.' in fragment
    assert 'Information architecture:' in fragment
    assert 'Avoid:' in fragment
