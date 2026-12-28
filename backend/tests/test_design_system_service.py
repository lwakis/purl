"""Unit tests for design-system extraction, validation and import/export."""

from types import SimpleNamespace

import pytest

from app.services import design_system_service as dss
from app.services.design_system_service import (
    UrlExtractionError,
    _assert_public_peer,
    _assert_public_url,
    _fetch_public,
    _hsl_to_hex,
    _parse_css_color,
    apply_design_system_to_html,
    contrast_ratio,
    default_tokens,
    design_system_markdown,
    design_system_prompt_block,
    extract_css_variables,
    extract_from_html,
    extract_from_url,
    figma_frames,
    figma_variables,
    import_design_system_css,
    import_figma_variables,
    normalize_design_system,
    normalize_hex,
    shadcn_css,
    tailwind_config,
    tokens_to_css_vars,
    validate_contrast,
    validate_design_system_contract,
)

_HTML = (
    '<!DOCTYPE html><html lang="en"><head><title>Brand</title>'
    '<style>'
    ':root{--background:#faf7f2;--foreground:#1c1917;--primary:#c2410c;--radius:12px}'
    'body{font-family:"Fraunces", serif;background:#faf7f2;color:#1c1917}'
    'h1{font-family:"Space Grotesk", sans-serif;font-size:3rem}'
    '.card{padding:24px;border-radius:16px;box-shadow:0 8px 24px rgba(0,0,0,.1)}'
    '</style></head><body>'
    '<header data-purl-section="header"><h1>Brand</h1></header>'
    '<section data-purl-section="hero"><h2>Hero</h2><p>Copy</p>'
    '<a href="#cta">Start</a><button>Go</button></section>'
    '<footer data-purl-section="footer"><p>Footer</p></footer>'
    '</body></html>'
)


def test_normalize_hex_handles_hex_rgb_and_invalid_values():
    assert normalize_hex('#abc') == '#AABBCC'
    assert normalize_hex('rgb(255, 0, 128)') == '#FF0080'
    assert normalize_hex('rgba(10, 20, 30, 0.5)') == '#0A141E'
    assert normalize_hex('not-a-color') is None


def test_default_tokens_apply_preset_swatch_and_fonts():
    tokens = default_tokens('swiss')
    assert tokens['fonts']['display'] == 'Archivo'
    assert tokens['radii'] == ['0px', '2px']
    assert tokens['fonts']['google_fonts'] == ['Archivo', 'Archivo']

    warm = default_tokens('warm')
    assert warm['fonts']['display'] == 'Fraunces'
    assert warm['radii'] == ['12px', '20px']

    plain = default_tokens(None)
    assert plain['colors']['background'] == '#F7F5F0'


def test_normalize_design_system_coerces_tokens_and_brand_kit():
    raw = {
        'name': 'Acme',
        'source': 'manual',
        'locked': True,
        'tokens': {
            'colors': {'primary': '#abc', 'unknown': '#fff', 'text': 'bad'},
            'fonts': {'display': ' Inter ', 'body': '', 'google_fonts': ['Inter', '']},
            'spacing': ['4px', '8px'],
            'radii': ['0px'],
            'shadows': ['0 1px 2px #000'],
            'type_scale': {'h1': '3rem', 'bad': ''},
        },
        'components': ['button', 'card'],
        'notes': 'Note',
        'brand_kit': {
            'logo_data_url': 'data:image/png;base64,AAAA',
            'logo_alt': 'Logo',
            'palette': ['#abc', '#abc', 'bad'],
        },
    }
    ds = normalize_design_system(raw)

    assert ds['name'] == 'Acme'
    assert ds['locked'] is True
    assert ds['tokens']['colors']['primary'] == '#AABBCC'
    assert ds['tokens']['colors']['text'] == '#171614'
    assert ds['tokens']['fonts']['display'] == 'Inter'
    assert ds['tokens']['fonts']['google_fonts'] == ['Inter']
    assert ds['tokens']['type_scale']['h1'] == '3rem'
    assert ds['brand_kit']['palette'] == ['#AABBCC']
    assert ds['components'] == ['button', 'card']

    fallback = normalize_design_system(None, preset_id='minimal')
    assert fallback['source'] == 'preset:minimal'
    assert fallback['tokens']['fonts']['display'] == 'Hanken Grotesk'


def test_extract_from_html_finds_tokens_and_components():
    ds = extract_from_html(_HTML, name='Brand', source='code')

    assert ds['name'] == 'Brand'
    assert ds['tokens']['colors']['background'] == '#FAF7F2'
    assert ds['tokens']['colors']['text'] == '#1C1917'
    assert ds['tokens']['colors']['primary'] == '#C2410C'
    assert ds['tokens']['fonts']['display'] == 'Fraunces'
    assert ds['tokens']['fonts']['body'] == 'Space Grotesk'
    assert '16px' in ds['tokens']['radii']
    assert '24px' in ds['tokens']['spacing']
    assert 'button' in ds['components']


def test_extract_css_variables_reads_root_block():
    variables = extract_css_variables('<style>:root{--primary:#123456;--space-1:4px}</style>')
    assert variables['--primary'] == '#123456'
    assert variables['--space-1'] == '4px'


def test_validate_contrast_and_contract():
    ds = normalize_design_system(
        {
            'tokens': {
                'colors': {
                    'background': '#FFFFFF',
                    'surface': '#FFFFFF',
                    'text': '#FFFFFF',
                    'muted': '#EEEEEE',
                    'primary': '#FFFFFE',
                    'accent': '#FFFFFD',
                    'border': '#FFFFFF',
                }
            }
        }
    )
    assert validate_contrast(ds)
    assert contrast_ratio('#000000', '#FFFFFF') > 20

    issues = validate_design_system_contract('<html><body><h1>Hi</h1></body></html>', ds)
    assert issues


def test_apply_design_system_to_html_and_css_vars():
    ds = normalize_design_system({'tokens': {'colors': {'primary': '#123456'}}})
    html = '<html><head></head><body><h1>Hi</h1></body></html>'
    applied = apply_design_system_to_html(html, ds)
    assert '--color-primary: #123456' in applied
    assert 'id="purl-design-tokens"' in applied

    css = tokens_to_css_vars(ds)
    assert '--color-primary: #123456' in css
    assert '--font-display' in css


def test_export_formats():
    ds = normalize_design_system({'name': 'Acme', 'tokens': {'colors': {'primary': '#123456'}}})
    markdown = design_system_markdown(ds)
    assert '# Acme' in markdown
    assert '#123456' in markdown

    tailwind = tailwind_config(ds)
    assert 'theme' in tailwind
    assert '#123456' in tailwind

    shadcn = shadcn_css(ds)
    assert '--primary: #123456' in shadcn
    assert '--radius:' in shadcn

    variables = figma_variables(ds)
    assert variables['variables']['color/primary']['value'] == '#123456'
    assert 'font/display' in variables['variables']

    prompt = design_system_prompt_block(ds)
    assert 'DESIGN SYSTEM' in prompt
    assert '#123456' in prompt
    assert design_system_prompt_block(None) == ''


def test_import_figma_variables_supports_tokens_studio_and_flat_shapes():
    payload = {
        'name': 'Figma',
        'variables': {
            'color/primary': {'value': '#abc'},
            'color/background': {'value': 'rgb(250, 247, 242)'},
            'font/display': {'value': 'Inter'},
            'font/body': {'value': 'Lora'},
            'spacing/1': {'value': '4px'},
            'spacing/2': {'value': '8px'},
            'radius/1': {'value': '6px'},
            'ignored': {'value': 123},
        },
    }
    ds = import_figma_variables(payload)
    assert ds['name'] == 'Figma'
    assert ds['tokens']['colors']['primary'] == '#AABBCC'
    assert ds['tokens']['fonts']['display'] == 'Inter'
    assert ds['tokens']['spacing'][:2] == ['4px', '8px']
    assert ds['tokens']['radii'][0] == '6px'

    tokens_shape = import_figma_variables(
        {'tokens': {'colors': {'primary': '#123456'}, 'fonts': {'display': 'Inter'}}}
    )
    assert tokens_shape['tokens']['colors']['primary'] == '#123456'

    with pytest.raises(ValueError, match='Expected a JSON object'):
        import_figma_variables([])  # type: ignore[arg-type]
    with pytest.raises(ValueError, match='Expected a variables object'):
        import_figma_variables({'variables': []})


def test_css_color_helpers():
    assert _parse_css_color('hsl(0, 100%, 50%)') == '#FF0000'
    assert _parse_css_color('0 100% 50%') == '#FF0000'
    assert _parse_css_color('hsl(120 100% 25%)') == '#008000'
    assert _parse_css_color('not-a-color') is None
    assert _hsl_to_hex(0, 0, 50) == '#808080'


def test_import_design_system_css_supports_shadcn_and_tailwind():
    css = (
        ':root{--background:#faf7f2;--foreground:#1c1917;--primary:#c2410c;'
        '--muted-foreground:#6b665e;--font-display:"Space Grotesk", sans-serif;'
        '--font-body:"DM Sans", sans-serif;--radius:12px;--radius-2:16px;'
        '--space-1:4px;--space-2:8px}'
    )
    ds = import_design_system_css(css)
    assert ds['tokens']['colors']['background'] == '#FAF7F2'
    assert ds['tokens']['colors']['text'] == '#1C1917'
    assert ds['tokens']['colors']['muted'] == '#6B665E'
    assert ds['tokens']['fonts']['display'] == 'Space Grotesk'
    assert ds['tokens']['radii'][0] == '12px'
    assert ds['tokens']['spacing'][1] == '8px'

    tailwind = (
        'module.exports = { theme: { extend: { colors: { primary: "#123456", background: "#ffffff" },'
        ' fontFamily: { display: ["Inter"], body: ["Lora"] },'
        ' borderRadius: { sm: "4px", lg: "12px" }, spacing: { sm: "4px", md: "8px" } } } }'
    )
    tw = import_design_system_css(tailwind)
    assert tw['tokens']['colors']['primary'] == '#123456'
    assert tw['tokens']['fonts']['display'] == 'Inter'
    assert tw['tokens']['radii'] == ['4px', '12px']
    assert tw['tokens']['spacing'] == ['4px', '8px']

    with pytest.raises(ValueError, match='Expected CSS'):
        import_design_system_css('   ')
    with pytest.raises(ValueError, match='No design tokens'):
        import_design_system_css('body { color: red; }')


def test_figma_frames_builds_page_and_section_tree():
    page = SimpleNamespace(
        slug='home',
        title='Home',
        html=_HTML,
    )
    frames = figma_frames('Site', [page], None)
    assert frames['name'] == 'Site'
    assert frames['frames'][0]['slug'] == 'home'
    sections = frames['frames'][0]['sections']
    assert sections[0]['name'] == 'Brand'
    assert sections[0]['height'] == 120
    assert sections[1]['texts']
    assert sections[2]['height'] == 240

    empty = figma_frames(None, [SimpleNamespace(slug='', title='', html='')], None)
    assert empty['frames'][0]['sections'][0]['id'] == 'page'


def test_assert_public_url_rejects_private_and_invalid_urls(monkeypatch):
    with pytest.raises(UrlExtractionError, match='Only http'):
        _assert_public_url('ftp://example.com')
    with pytest.raises(UrlExtractionError, match='Only http'):
        _assert_public_url('https://')

    def private(*args, **kwargs):
        return [(2, 1, 6, '', ('127.0.0.1', 443))]

    monkeypatch.setattr(dss.socket, 'getaddrinfo', private)
    with pytest.raises(UrlExtractionError, match='Private or local'):
        _assert_public_url('https://example.com')

    def public(*args, **kwargs):
        return [(2, 1, 6, '', ('93.184.216.34', 443))]

    monkeypatch.setattr(dss.socket, 'getaddrinfo', public)
    _assert_public_url('https://example.com')

    def fail(*args, **kwargs):
        raise dss.socket.gaierror('no dns')

    monkeypatch.setattr(dss.socket, 'getaddrinfo', fail)
    with pytest.raises(UrlExtractionError, match='Host could not be resolved'):
        _assert_public_url('https://example.com')


def test_assert_public_peer_checks_network_stream():
    _assert_public_peer(SimpleNamespace(extensions={}))

    stream = SimpleNamespace(get_extra_info=lambda key: ('93.184.216.34', 443))
    _assert_public_peer(SimpleNamespace(extensions={'network_stream': stream}))

    private_stream = SimpleNamespace(get_extra_info=lambda key: ('10.0.0.1', 443))
    with pytest.raises(UrlExtractionError, match='Private or local'):
        _assert_public_peer(SimpleNamespace(extensions={'network_stream': private_stream}))

    bad_stream = SimpleNamespace(get_extra_info=lambda key: ('not-an-ip', 443))
    with pytest.raises(UrlExtractionError, match='Could not verify'):
        _assert_public_peer(SimpleNamespace(extensions={'network_stream': bad_stream}))

    broken_stream = SimpleNamespace(get_extra_info=lambda key: (_ for _ in ()).throw(OSError()))
    _assert_public_peer(SimpleNamespace(extensions={'network_stream': broken_stream}))


class _FakeStreamResponse:
    def __init__(
        self, status_code=200, headers=None, body=b'<html></html>', url='https://example.com'
    ):
        self.status_code = status_code
        self.headers = headers or {}
        self.body = body
        self.url = url
        self.extensions = {}

    async def aiter_bytes(self):
        yield self.body

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class _FakeClient:
    def __init__(self, responses):
        self.responses = list(responses)
        self.urls = []

    def stream(self, method, url):
        self.urls.append(url)
        return self.responses.pop(0)


async def test_fetch_public_follows_redirects_and_enforces_limits(monkeypatch):
    monkeypatch.setattr(dss, '_assert_public_url', lambda url: None)

    client = _FakeClient(
        [
            _FakeStreamResponse(302, {'location': '/next'}),
            _FakeStreamResponse(200, body=b'<html>ok</html>', url='https://example.com/next'),
        ]
    )
    url, body = await _fetch_public(client, 'https://example.com', 1000)
    assert url == 'https://example.com/next'
    assert body == b'<html>ok</html>'
    assert client.urls == ['https://example.com', 'https://example.com/next']

    too_big = _FakeClient([_FakeStreamResponse(200, body=b'x' * 20)])
    with pytest.raises(UrlExtractionError, match='too large'):
        await _fetch_public(too_big, 'https://example.com', 10)

    missing_location = _FakeClient([_FakeStreamResponse(302, {})])
    with pytest.raises(UrlExtractionError, match='Redirect without a location'):
        await _fetch_public(missing_location, 'https://example.com', 100)

    http_error = _FakeClient([_FakeStreamResponse(404)])
    with pytest.raises(UrlExtractionError, match='HTTP 404'):
        await _fetch_public(http_error, 'https://example.com', 100)

    loop = _FakeClient([_FakeStreamResponse(302, {'location': '/loop'}) for _ in range(5)])
    with pytest.raises(UrlExtractionError, match='Too many redirects'):
        await _fetch_public(loop, 'https://example.com', 100)


async def test_extract_from_url_builds_design_system_and_meta(monkeypatch):
    monkeypatch.setattr(dss, '_assert_public_url', lambda url: None)

    class FakeAsyncClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return False

    async def fake_fetch(client, url, limit):
        if url.endswith('.css'):
            return url, b':root{--primary:#123456}'
        return url, _HTML.encode()

    monkeypatch.setattr(dss.httpx, 'AsyncClient', FakeAsyncClient)
    monkeypatch.setattr(dss, '_fetch_public', fake_fetch)

    result = await extract_from_url('https://example.com')
    assert result['url'] == 'https://example.com'
    assert result['design_system']['name'] == 'Brand'
    assert result['meta']['title'] == 'Brand'
    assert result['meta']['headings']
    assert result['meta']['nav']

    async def failing_fetch(client, url, limit):
        raise dss.httpx.HTTPError('network down')

    monkeypatch.setattr(dss, '_fetch_public', failing_fetch)
    with pytest.raises(UrlExtractionError, match='Could not fetch URL'):
        await extract_from_url('https://example.com')
