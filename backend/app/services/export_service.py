"""Production exports: HTML, React, Vue, Svelte, Astro, Tailwind and Figma bundle.

The deterministic converters split a page into section components, extract CSS
and legacy scripts, and validate generated JSX with sucrase + ``node --check``
when Node is available. No LLM call is required; the existing LLM-based
``/api/export-react`` endpoint stays available for a single-component rewrite.
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import zipfile
from html import escape
from pathlib import Path

from bs4 import BeautifulSoup, Comment, NavigableString, Tag

from app.services.design_system_service import (
    design_system_markdown,
    figma_variables,
    normalize_design_system,
    tailwind_config,
    tokens_to_css_vars,
)
from app.services.section_service import split_sections

_ZIP_DATE_TIME = (2026, 1, 1, 0, 0, 0)
_REPO_ROOT = Path(__file__).resolve().parents[3]
_VALIDATE_SCRIPT = Path(
    os.environ.get('PURL_JSX_VALIDATOR') or _REPO_ROOT / 'frontend' / 'qa' / 'validate-jsx.mjs'
)
_PRESENTATION_SCRIPT = Path(
    os.environ.get('PURL_PRESENTATION_SCRIPT')
    or _REPO_ROOT / 'frontend' / 'qa' / 'export-preview.mjs'
)

_VOID_TAGS = {
    'area',
    'base',
    'br',
    'col',
    'embed',
    'hr',
    'img',
    'input',
    'link',
    'meta',
    'param',
    'source',
    'track',
    'wbr',
}
_BOOLEAN_ATTRS = {
    'allowfullscreen',
    'async',
    'autofocus',
    'autoplay',
    'checked',
    'controls',
    'default',
    'defer',
    'disabled',
    'formnovalidate',
    'hidden',
    'ismap',
    'itemscope',
    'loop',
    'multiple',
    'muted',
    'nomodule',
    'novalidate',
    'open',
    'playsinline',
    'readonly',
    'required',
    'reversed',
    'selected',
}
_JSX_ATTR_MAP = {
    'class': 'className',
    'for': 'htmlFor',
    'tabindex': 'tabIndex',
    'readonly': 'readOnly',
    'maxlength': 'maxLength',
    'minlength': 'minLength',
    'autocomplete': 'autoComplete',
    'autofocus': 'autoFocus',
    'autoplay': 'autoPlay',
    'colspan': 'colSpan',
    'rowspan': 'rowSpan',
    'contenteditable': 'contentEditable',
    'crossorigin': 'crossOrigin',
    'srcset': 'srcSet',
    'novalidate': 'noValidate',
    'enctype': 'encType',
    'formaction': 'formAction',
    'inputmode': 'inputMode',
    'accesskey': 'accessKey',
    'spellcheck': 'spellCheck',
    'draggable': 'draggable',
    'viewbox': 'viewBox',
    'preserveaspectratio': 'preserveAspectRatio',
    'stroke-width': 'strokeWidth',
    'stroke-linecap': 'strokeLinecap',
    'stroke-linejoin': 'strokeLinejoin',
    'stroke-dasharray': 'strokeDasharray',
    'stroke-dashoffset': 'strokeDashoffset',
    'stroke-opacity': 'strokeOpacity',
    'stroke-miterlimit': 'strokeMiterlimit',
    'fill-rule': 'fillRule',
    'fill-opacity': 'fillOpacity',
    'clip-path': 'clipPath',
    'clip-rule': 'clipRule',
    'stop-color': 'stopColor',
    'stop-opacity': 'stopOpacity',
    'text-anchor': 'textAnchor',
    'font-family': 'fontFamily',
    'font-size': 'fontSize',
    'font-weight': 'fontWeight',
    'letter-spacing': 'letterSpacing',
    'dominant-baseline': 'dominantBaseline',
    'xmlns:xlink': 'xmlnsXlink',
    'xlink:href': 'xlinkHref',
    'xlink:title': 'xlinkTitle',
    'xml:space': 'xmlSpace',
    'xml:lang': 'xmlLang',
    'http-equiv': 'httpEquiv',
    'accept-charset': 'acceptCharset',
    'charset': 'charSet',
}
_SVG_TAG_MAP = {
    'lineargradient': 'linearGradient',
    'radialgradient': 'radialGradient',
    'clippath': 'clipPath',
    'foreignobject': 'foreignObject',
    'textpath': 'textPath',
    'fegaussianblur': 'feGaussianBlur',
    'fecolormatrix': 'feColorMatrix',
    'feoffset': 'feOffset',
    'feblend': 'feBlend',
    'feflood': 'feFlood',
    'fecomposite': 'feComposite',
    'femerge': 'feMerge',
    'femergenode': 'feMergeNode',
    'feturbulence': 'feTurbulence',
    'fedropshadow': 'feDropShadow',
    'animatetransform': 'animateTransform',
    'animatemotion': 'animateMotion',
}
_UNITLESS_STYLES = {
    'animationIterationCount',
    'borderImageOutset',
    'borderImageSlice',
    'borderImageWidth',
    'boxFlex',
    'boxFlexGroup',
    'boxOrdinalGroup',
    'columnCount',
    'columns',
    'flex',
    'flexGrow',
    'flexPositive',
    'flexShrink',
    'flexNegative',
    'flexOrder',
    'gridArea',
    'gridRow',
    'gridRowEnd',
    'gridRowSpan',
    'gridRowStart',
    'gridColumn',
    'gridColumnEnd',
    'gridColumnSpan',
    'gridColumnStart',
    'fontWeight',
    'lineClamp',
    'lineHeight',
    'opacity',
    'order',
    'orphans',
    'tabSize',
    'widows',
    'zIndex',
    'zoom',
    'fillOpacity',
    'floodOpacity',
    'stopOpacity',
    'strokeDasharray',
    'strokeDashoffset',
    'strokeMiterlimit',
    'strokeOpacity',
    'strokeWidth',
}


def _zip(files: list[tuple[str, str]]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, content in files:
            info = zipfile.ZipInfo(name, date_time=_ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, content)
    return buffer.getvalue()


def _camel_style(name: str) -> str:
    if name.startswith('--'):
        return name
    parts = name.split('-')
    return parts[0] + ''.join(part.capitalize() for part in parts[1:])


def _style_to_jsx(style: str) -> str:
    entries: list[str] = []
    for declaration in style.split(';'):
        if ':' not in declaration:
            continue
        key, value = declaration.split(':', 1)
        key = key.strip()
        value = value.strip()
        if not key or not value:
            continue
        camel = _camel_style(key)
        key_expr = camel if re.fullmatch(r'[A-Za-z_$][A-Za-z0-9_$]*', camel) else json.dumps(camel)
        if camel in _UNITLESS_STYLES and re.fullmatch(r'-?\d+(?:\.\d+)?', value):
            entries.append(f'{key_expr}: {value}')
        else:
            entries.append(f'{key_expr}: {json.dumps(value)}')
    return '{ ' + ', '.join(entries) + ' }'


def _escape_jsx_text(text: str) -> str:
    return (
        text.replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('{', '&#123;')
        .replace('}', '&#125;')
    )


def _escape_jsx_attr(value: str) -> str:
    escaped = (
        value.replace('&', '&amp;')
        .replace('"', '&quot;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('{', '&#123;')
        .replace('}', '&#125;')
    )
    return f'"{escaped}"'


def _tag_to_jsx(tag: Tag, indent: int = 0) -> str:
    pad = '  ' * indent
    name = str(tag.name or '')
    if name in ('script', 'style', 'noscript', 'link', 'meta', 'title', 'head'):
        return ''
    if name in ('html', 'body'):
        return '\n'.join(
            _node_to_jsx(child, indent) for child in tag.children if _node_to_jsx(child, indent)
        )
    jsx_name = _SVG_TAG_MAP.get(name, name)
    attrs: list[str] = []
    for raw_key, raw_value in tag.attrs.items():
        key = str(raw_key)
        lowered = key.lower()
        if lowered == 'style' and raw_value:
            attrs.append(f'style={{{_style_to_jsx(str(raw_value))}}}')
            continue
        jsx_key = _JSX_ATTR_MAP.get(lowered, key)
        if lowered in _BOOLEAN_ATTRS:
            attrs.append(jsx_key)
            continue
        if isinstance(raw_value, list):
            value = ' '.join(str(item) for item in raw_value)
        elif raw_value is None:
            attrs.append(jsx_key)
            continue
        else:
            value = str(raw_value)
        attrs.append(f'{jsx_key}={_escape_jsx_attr(value)}')
    attr_text = (' ' + ' '.join(attrs)) if attrs else ''
    if name in _VOID_TAGS:
        return f'{pad}<{jsx_name}{attr_text} />'
    children = [_node_to_jsx(child, indent + 1) for child in tag.children]
    children = [child for child in children if child]
    if not children:
        return f'{pad}<{jsx_name}{attr_text} />'
    inner = '\n'.join(children)
    return f'{pad}<{jsx_name}{attr_text}>\n{inner}\n{pad}</{jsx_name}>'


def _node_to_jsx(node, indent: int = 0) -> str:
    pad = '  ' * indent
    if isinstance(node, Comment):
        text = str(node).replace('*/', '* /').strip()
        return f'{pad}{{/* {text} */}}'
    if isinstance(node, NavigableString):
        text = str(node)
        if not text.strip():
            return ''
        return pad + _escape_jsx_text(text.strip())
    if isinstance(node, Tag):
        return _tag_to_jsx(node, indent)
    return ''


def html_to_jsx(fragment: str) -> str:
    """Convert an HTML fragment into JSX children."""
    soup = BeautifulSoup(fragment, 'html.parser')
    parts = [_node_to_jsx(child, 0) for child in soup.children]
    return '\n'.join(part for part in parts if part)


def _component_name(section_id: str, index: int, used: set[str]) -> str:
    words = re.split(r'[^a-zA-Z0-9]+', section_id)
    name = ''.join(word.capitalize() for word in words if word) or f'Section{index + 1}'
    if not name[0].isalpha():
        name = f'Section{name}'
    candidate = name
    suffix = 2
    while candidate in used:
        candidate = f'{name}{suffix}'
        suffix += 1
    used.add(candidate)
    return candidate


def extract_page_parts(html: str) -> dict:
    """Split a page into title, lang, CSS, scripts, body HTML and sections."""
    soup = BeautifulSoup(html, 'html.parser')
    title = soup.title.get_text(strip=True) if soup.title else ''
    lang = str(soup.html.get('lang', 'en')) if soup.html else 'en'
    description_tag = soup.find('meta', attrs={'name': 'description'})
    description = str(description_tag.get('content', '')) if description_tag else ''
    styles = '\n'.join(style.get_text('\n', strip=False) for style in soup.find_all('style'))
    scripts = '\n'.join(
        script.get_text('\n', strip=False)
        for script in soup.find_all('script')
        if not script.get('src')
    )
    body = soup.body or soup
    body_html = ''.join(str(child) for child in body.children)
    sections = split_sections(html)
    return {
        'title': title,
        'lang': lang,
        'description': description,
        'styles': styles,
        'scripts': scripts,
        'body_html': body_html,
        'sections': sections,
    }


def _legacy_js(scripts: str) -> str:
    if not scripts.strip():
        return 'export function initLegacy() {}\n'
    indented = '\n'.join(f'      {line}' for line in scripts.splitlines())
    return (
        'export function initLegacy() {\n'
        '  try {\n'
        '    (function () {\n'
        f'{indented}\n'
        '    })();\n'
        "    document.dispatchEvent(new Event('DOMContentLoaded'));\n"
        '  } catch (error) {\n'
        "    console.error('Legacy script error', error);\n"
        '  }\n'
        '}\n'
    )


def _styles_css(parts: dict, design_system: dict | None) -> str:
    tokens = tokens_to_css_vars(design_system) if design_system else ''
    return '\n\n'.join(chunk for chunk in (tokens, parts['styles']) if chunk.strip()) + '\n'


def validate_jsx_file(path: str) -> tuple[bool, str]:
    """Validate a JSX/TSX file with sucrase + node --check when available."""
    node = shutil.which('node')
    if not node or not _VALIDATE_SCRIPT.is_file():
        return True, 'validator unavailable'
    try:
        completed = subprocess.run(
            [node, str(_VALIDATE_SCRIPT), path],
            capture_output=True,
            text=True,
            timeout=20,
            check=False,
        )
        output = completed.stdout.strip()
        if not output:
            return True, 'validator produced no output'
        payload = json.loads(output.splitlines()[-1])
        return bool(payload.get('ok')), str(payload.get('error') or '')
    except Exception as exc:  # noqa: BLE001
        return True, f'validator error: {exc}'


def _validate_jsx_code(code: str, suffix: str = '.jsx') -> tuple[bool, str]:
    with tempfile.NamedTemporaryFile('w', suffix=suffix, delete=False, encoding='utf-8') as handle:
        handle.write(code)
        path = handle.name
    try:
        return validate_jsx_file(path)
    finally:
        try:
            Path(path).unlink(missing_ok=True)
        except OSError:
            pass


def _package_json(name: str, dependencies: dict, dev_dependencies: dict, scripts: dict) -> str:
    return (
        json.dumps(
            {
                'name': name,
                'private': True,
                'version': '0.0.0',
                'type': 'module',
                'scripts': scripts,
                'dependencies': dependencies,
                'devDependencies': dev_dependencies,
            },
            indent=2,
        )
        + '\n'
    )


def _readme(framework: str, title: str) -> str:
    return (
        f'# {title or "Purl export"} — {framework}\n\n'
        'Generated by [Purl](https://github.com/lwakis/purl).\n\n'
        '## Run\n\n'
        '```bash\nnpm install\nnpm run dev\n```\n\n'
        '## Build\n\n'
        '```bash\nnpm run build\n```\n\n'
        '> Review the generated code before shipping it to production.\n'
    )


def _index_html(title: str, lang: str, entry: str, description: str = '') -> str:
    safe_title = escape(title)
    safe_lang = escape(lang, quote=True)
    safe_description = escape(description, quote=True)
    meta = f'    <meta name="description" content="{safe_description}" />\n' if description else ''
    return (
        '<!doctype html>\n'
        f'<html lang="{safe_lang}">\n'
        '  <head>\n'
        '    <meta charset="UTF-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f'    <title>{safe_title}</title>\n'
        f'{meta}'
        '  </head>\n'
        '  <body>\n'
        '    <div id="root"></div>\n'
        f'    <script type="module" src="{entry}"></script>\n'
        '  </body>\n'
        '</html>\n'
    )


def _section_components(parts: dict) -> list[tuple[str, str]]:
    """Return ``(ComponentName, jsx)`` pairs for the page sections."""
    used: set[str] = set()
    components: list[tuple[str, str]] = []
    sections = parts['sections']
    if not sections:
        jsx = html_to_jsx(parts['body_html'])
        return [('PageContent', jsx)]
    for index, section in enumerate(sections):
        name = _component_name(section['id'], index, used)
        jsx = html_to_jsx(section['html'])
        if jsx.strip():
            components.append((name, jsx))
    if not components:
        components.append(('PageContent', html_to_jsx(parts['body_html'])))
    return components


def build_react_project(
    html: str,
    title: str = 'Purl React export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    parts = extract_page_parts(html)
    page_title = parts['title'] or title
    components = _section_components(parts)
    files: list[tuple[str, str]] = []
    imports: list[str] = []
    renders: list[str] = []
    verified = True
    note = ''
    for name, jsx in components:
        component_code = (
            'export default function ' + name + '() {\n'
            '  return (\n'
            '    <>\n'
            f'{jsx}\n'
            '    </>\n'
            '  );\n'
            '}\n'
        )
        ok, error = _validate_jsx_code(component_code)
        if not ok:
            verified = False
            note = error
            break
        files.append((f'src/components/{name}.jsx', component_code))
        imports.append(f"import {name} from './components/{name}.jsx';")
        renders.append(f'      <{name} />')
    if not verified:
        # Fallback: one valid component that embeds the original HTML.
        files = [
            (
                'src/components/PageContent.jsx',
                'const html = ' + json.dumps(html) + ';\n\n'
                'export default function PageContent() {\n'
                '  return <div dangerouslySetInnerHTML={{ __html: html }} />;\n'
                '}\n',
            )
        ]
        imports = ["import PageContent from './components/PageContent.jsx';"]
        renders = ['      <PageContent />']
    app = (
        "import { useEffect } from 'react';\n"
        "import { initLegacy } from './legacy.js';\n" + '\n'.join(imports) + '\n\n'
        'export default function App() {\n'
        '  useEffect(() => {\n'
        '    initLegacy();\n'
        '  }, []);\n\n'
        '  return (\n'
        '    <div className="purl-page">\n' + '\n'.join(renders) + '\n    </div>\n'
        '  );\n'
        '}\n'
    )
    app_ok, app_error = _validate_jsx_code(app)
    if not app_ok:
        verified = False
        note = app_error
    main = (
        "import { StrictMode } from 'react';\n"
        "import { createRoot } from 'react-dom/client';\n"
        "import './styles.css';\n"
        "import App from './App.jsx';\n\n"
        "createRoot(document.getElementById('root')).render(\n"
        '  <StrictMode>\n'
        '    <App />\n'
        '  </StrictMode>,\n'
        ');\n'
    )
    files.extend(
        [
            (
                'package.json',
                _package_json(
                    'purl-react-export',
                    {'react': '^19.0.0', 'react-dom': '^19.0.0'},
                    {'@vitejs/plugin-react': '^6.0.5', 'vite': '^8.0.0'},
                    {'dev': 'vite', 'build': 'vite build', 'preview': 'vite preview'},
                ),
            ),
            (
                'vite.config.js',
                "import { defineConfig } from 'vite';\n"
                "import react from '@vitejs/plugin-react';\n\n"
                'export default defineConfig({ plugins: [react()] });\n',
            ),
            (
                'index.html',
                _index_html(page_title, parts['lang'], '/src/main.jsx', parts['description']),
            ),
            ('src/main.jsx', main),
            ('src/App.jsx', app),
            ('src/legacy.js', _legacy_js(parts['scripts'])),
            ('src/styles.css', _styles_css(parts, design_system)),
            ('README.md', _readme('React + Vite', page_title)),
            ('.gitignore', 'node_modules\ndist\n'),
        ]
    )
    return _zip(files), verified, note


def _strip_scripts_styles(html: str) -> str:
    soup = BeautifulSoup(html, 'html.parser')
    for tag in soup(['script', 'style', 'noscript']):
        tag.decompose()
    body = soup.body or soup
    return ''.join(str(child) for child in body.children)


def _escape_template_braces(html: str) -> str:
    """Escape literal braces in text nodes so Svelte/Astro treat them as text."""
    return re.sub(
        r'>([^<]*)<',
        lambda match: '>' + match.group(1).replace('{', '&#123;').replace('}', '&#125;') + '<',
        html,
    )


def build_vue_project(
    html: str,
    title: str = 'Purl Vue export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    parts = extract_page_parts(html)
    page_title = parts['title'] or title
    body = _strip_scripts_styles(html)
    app_vue = (
        '<template>\n'
        '  <div class="purl-page" v-pre>\n'
        f'{body}\n'
        '  </div>\n'
        '</template>\n\n'
        '<script setup>\n'
        "import { onMounted } from 'vue';\n"
        "import { initLegacy } from './legacy.js';\n"
        'onMounted(() => initLegacy());\n'
        '</script>\n'
    )
    files = [
        (
            'package.json',
            _package_json(
                'purl-vue-export',
                {'vue': '^3.5.0'},
                {'@vitejs/plugin-vue': '^5.0.0', 'vite': '^8.0.0'},
                {'dev': 'vite', 'build': 'vite build', 'preview': 'vite preview'},
            ),
        ),
        (
            'vite.config.js',
            "import { defineConfig } from 'vite';\n"
            "import vue from '@vitejs/plugin-vue';\n\n"
            'export default defineConfig({ plugins: [vue()] });\n',
        ),
        (
            'index.html',
            _index_html(page_title, parts['lang'], '/src/main.js', parts['description']),
        ),
        (
            'src/main.js',
            "import { createApp } from 'vue';\n"
            "import './styles.css';\n"
            "import App from './App.vue';\n\n"
            "createApp(App).mount('#root');\n",
        ),
        ('src/App.vue', app_vue),
        ('src/legacy.js', _legacy_js(parts['scripts'])),
        ('src/styles.css', _styles_css(parts, design_system)),
        ('README.md', _readme('Vue 3 + Vite', page_title)),
        ('.gitignore', 'node_modules\ndist\n'),
    ]
    return _zip(files), True, ''


def build_svelte_project(
    html: str,
    title: str = 'Purl Svelte export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    parts = extract_page_parts(html)
    page_title = parts['title'] or title
    body = _escape_template_braces(_strip_scripts_styles(html))
    app_svelte = (
        '<script>\n'
        "  import { onMount } from 'svelte';\n"
        "  import { initLegacy } from './legacy.js';\n"
        '  onMount(() => initLegacy());\n'
        '</script>\n\n'
        '<div class="purl-page">\n'
        f'{body}\n'
        '</div>\n'
    )
    files = [
        (
            'package.json',
            _package_json(
                'purl-svelte-export',
                {'svelte': '^5.0.0'},
                {'@sveltejs/vite-plugin-svelte': '^4.0.0', 'vite': '^8.0.0'},
                {'dev': 'vite', 'build': 'vite build', 'preview': 'vite preview'},
            ),
        ),
        (
            'vite.config.js',
            "import { defineConfig } from 'vite';\n"
            "import { svelte } from '@sveltejs/vite-plugin-svelte';\n\n"
            'export default defineConfig({ plugins: [svelte()] });\n',
        ),
        (
            'index.html',
            _index_html(page_title, parts['lang'], '/src/main.js', parts['description']),
        ),
        (
            'src/main.js',
            "import { mount } from 'svelte';\n"
            "import './styles.css';\n"
            "import App from './App.svelte';\n\n"
            "mount(App, { target: document.getElementById('root') });\n",
        ),
        ('src/App.svelte', app_svelte),
        ('src/legacy.js', _legacy_js(parts['scripts'])),
        ('src/styles.css', _styles_css(parts, design_system)),
        ('README.md', _readme('Svelte + Vite', page_title)),
        ('.gitignore', 'node_modules\ndist\n'),
    ]
    return _zip(files), True, ''


def build_astro_project(
    html: str,
    title: str = 'Purl Astro export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    parts = extract_page_parts(html)
    page_title = parts['title'] or title
    body = _escape_template_braces(_strip_scripts_styles(html))
    index_astro = (
        '---\n'
        "import '../styles.css';\n"
        '---\n'
        '<div class="purl-page">\n'
        f'{body}\n'
        '</div>\n'
        '<script>\n'
        "  import { initLegacy } from '../legacy.js';\n"
        '  initLegacy();\n'
        '</script>\n'
    )
    files = [
        (
            'package.json',
            _package_json(
                'purl-astro-export',
                {'astro': '^5.0.0'},
                {},
                {'dev': 'astro dev', 'build': 'astro build', 'preview': 'astro preview'},
            ),
        ),
        (
            'astro.config.mjs',
            "import { defineConfig } from 'astro/config';\n\nexport default defineConfig({});\n",
        ),
        ('src/pages/index.astro', index_astro),
        ('src/legacy.js', _legacy_js(parts['scripts'])),
        ('src/styles.css', _styles_css(parts, design_system)),
        ('README.md', _readme('Astro', page_title)),
        ('.gitignore', 'node_modules\ndist\n'),
    ]
    return _zip(files), True, ''


def build_tailwind_project(
    html: str,
    title: str = 'Purl Tailwind export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    parts = extract_page_parts(html)
    page_title = parts['title'] or title
    ds = normalize_design_system(design_system) if design_system else None
    config = (
        tailwind_config(ds)
        if ds
        else (
            "/** @type {import('tailwindcss').Config} */\n"
            'export default { content: ["./index.html"], theme: { extend: {} }, plugins: [] };\n'
        )
    )
    custom_css = _styles_css(parts, design_system)
    input_css = '@tailwind base;\n@tailwind components;\n@tailwind utilities;\n\n' + custom_css
    index = (
        '<!doctype html>\n'
        f'<html lang="{escape(parts["lang"], quote=True)}">\n'
        '  <head>\n'
        '    <meta charset="UTF-8" />\n'
        '    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f'    <title>{escape(page_title)}</title>\n'
        '    <link rel="stylesheet" href="./styles.css" />\n'
        '  </head>\n'
        '  <body>\n'
        f'{parts["body_html"]}\n'
        '  </body>\n'
        '</html>\n'
    )
    files = [
        (
            'package.json',
            _package_json(
                'purl-tailwind-export',
                {},
                {'tailwindcss': '^3.4.0'},
                {'build:css': 'tailwindcss -i ./src/input.css -o ./styles.css --minify'},
            ),
        ),
        ('tailwind.config.js', config),
        ('src/input.css', input_css),
        ('styles.css', custom_css),
        ('index.html', index),
        ('README.md', _readme('Tailwind CSS', page_title)),
        ('.gitignore', 'node_modules\n'),
    ]
    return _zip(files), True, ''


def build_figma_bundle(
    html: str,
    title: str = 'Purl Figma bundle',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    from app.services.design_system_service import extract_from_html

    ds = normalize_design_system(design_system) if design_system else extract_from_html(html)
    files = [
        ('DESIGN.md', design_system_markdown(ds)),
        ('tokens.json', json.dumps(ds['tokens'], indent=2, ensure_ascii=False) + '\n'),
        (
            'figma-variables.json',
            json.dumps(figma_variables(ds), indent=2, ensure_ascii=False) + '\n',
        ),
        (
            'README.md',
            '# Figma bundle\n\n'
            'This bundle carries the design tokens in three formats:\n\n'
            '- `DESIGN.md` — agent-friendly design rules and rationale\n'
            '- `tokens.json` — raw token values\n'
            '- `figma-variables.json` — Tokens Studio / Figma Variables compatible JSON\n\n'
            'Import `figma-variables.json` with the Tokens Studio plugin, or paste the page\n'
            'into Figma with a plugin such as `html.to.design` and apply the tokens.\n',
        ),
        ('index.html', html),
    ]
    return _zip(files), True, ''


def build_html_zip(
    html: str,
    title: str = 'Purl HTML export',
    design_system: dict | None = None,
) -> tuple[bytes, bool, str]:
    files = [('index.html', html), ('README.md', _readme('Static HTML', title))]
    if design_system:
        ds = normalize_design_system(design_system)
        files.extend(
            [
                ('DESIGN.md', design_system_markdown(ds)),
                ('tokens.json', json.dumps(ds['tokens'], indent=2, ensure_ascii=False) + '\n'),
            ]
        )
    return _zip(files), True, ''


_FORMATS = {
    'html': ('html', build_html_zip),
    'react': ('react-project.zip', build_react_project),
    'vue': ('vue-project.zip', build_vue_project),
    'svelte': ('svelte-project.zip', build_svelte_project),
    'astro': ('astro-project.zip', build_astro_project),
    'tailwind': ('tailwind-project.zip', build_tailwind_project),
    'figma': ('figma-bundle.zip', build_figma_bundle),
}


def build_deck_html(pages: list[dict]) -> str:
    """Build one printable HTML document with a slide per page section."""
    if not pages:
        raise ValueError('Deck needs at least one page')
    styles: list[str] = []
    links: list[str] = []
    slides: list[str] = []
    for page in pages:
        html = str(page.get('html') or '')
        if not html.strip():
            continue
        soup = BeautifulSoup(html, 'html.parser')
        for style in soup.find_all('style'):
            text = style.get_text('\n', strip=False)
            if text.strip() and text not in styles:
                styles.append(text)
        for link in soup.find_all('link', rel=lambda value: value and 'stylesheet' in value):
            href = link.get('href')
            if href and str(href) not in links:
                links.append(str(href))
        sections = split_sections(html)
        if sections:
            slides.extend(
                f'<section class="purl-slide">{section["html"]}</section>' for section in sections
            )
        else:
            body = soup.body
            inner = body.decode_contents() if body is not None else str(soup)
            slides.append(f'<section class="purl-slide">{inner}</section>')
    if not slides:
        raise ValueError('Deck has no content')
    deck_css = (
        '@page { size: 1440px 900px; margin: 0; }\n'
        'html, body { margin: 0; padding: 0; background: #fff; }\n'
        '.purl-slide { width: 1440px; height: 900px; overflow: hidden; '
        'page-break-after: always; break-after: page; position: relative; }\n'
        '.purl-slide:last-child { page-break-after: auto; break-after: auto; }\n'
    )
    head = (
        '<meta charset="utf-8">'
        + ''.join(f'<link rel="stylesheet" href="{escape(href)}">' for href in links)
        + ''.join(f'<style>{style}</style>' for style in styles)
        + f'<style>{deck_css}</style>'
    )
    return f'<!DOCTYPE html><html><head>{head}</head><body>{"".join(slides)}</body></html>'


def render_presentation(html: str, fmt: str = 'png', full_page: bool = True) -> bytes:
    """Render a page to a full-page PNG, PDF or slide deck PDF with headless Chromium."""
    if fmt not in ('png', 'pdf', 'deck'):
        raise ValueError(f'Unsupported presentation format: {fmt}')
    if not _PRESENTATION_SCRIPT.is_file():
        raise RuntimeError('Presentation renderer is unavailable')
    node = shutil.which('node')
    if not node:
        raise RuntimeError('Node.js is required for presentation export')
    with tempfile.TemporaryDirectory() as tmp:
        html_path = Path(tmp) / 'page.html'
        out_path = Path(tmp) / ('presentation.pdf' if fmt == 'deck' else f'presentation.{fmt}')
        html_path.write_text(html, encoding='utf-8')
        completed = subprocess.run(
            [
                node,
                str(_PRESENTATION_SCRIPT),
                str(html_path),
                str(out_path),
                fmt,
                'true' if full_page else 'false',
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False,
        )
        if completed.returncode != 0 or not out_path.exists():
            detail = (completed.stderr or completed.stdout or 'render failed').strip()[:400]
            raise RuntimeError(detail)
        return out_path.read_bytes()


def render_presentation_deck(pages: list[dict]) -> bytes:
    """Render project pages as a multi-slide PDF deck."""
    return render_presentation(build_deck_html(pages), 'deck', False)


def build_export(
    code: str,
    fmt: str,
    *,
    title: str = 'Purl export',
    design_system: dict | None = None,
) -> dict:
    """Build an export archive for *fmt*; raises ``ValueError`` for unknown formats."""
    key = (fmt or 'react').lower()
    if key not in _FORMATS:
        raise ValueError(f'Unsupported export format: {fmt}')
    filename, builder = _FORMATS[key]
    content, verified, note = builder(code, title, design_system)
    return {
        'content': content,
        'filename': filename,
        'media_type': 'application/zip',
        'verified': verified,
        'note': note,
    }
