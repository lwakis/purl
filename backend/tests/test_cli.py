"""Unit tests for the Purl command-line interface."""

import json
from argparse import Namespace

import pytest

from app import cli


class _FakeStreamResponse:
    def __init__(self, lines, status_code=200, body=b''):
        self.lines = lines
        self.status_code = status_code
        self.body = body

    def read(self):
        return self.body

    def iter_lines(self):
        return iter(self.lines)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class _FakeHTTPResponse:
    def __init__(self, payload, status_code=200):
        self.payload = payload
        self.status_code = status_code
        self.text = json.dumps(payload)

    def json(self):
        return self.payload


def _sse(event_type, content):
    return 'data: ' + json.dumps({'type': event_type, 'content': content})


def test_headers_and_base_helpers(monkeypatch):
    monkeypatch.setattr(cli, 'DEFAULT_TOKEN', '')
    assert cli._headers(None) == {'Content-Type': 'application/json'}
    assert cli._headers('secret')['Authorization'] == 'Bearer secret'
    assert cli._base('https://example.com/') == 'https://example.com'
    monkeypatch.setattr(cli, 'DEFAULT_URL', 'http://localhost:8000')
    assert cli._base(None) == 'http://localhost:8000'


def test_stream_post_collects_events_and_handles_errors(monkeypatch, capsys):
    lines = [
        'event: ping',
        _sse('analysis', 'thinking'),
        _sse('code', '<html>'),
        _sse('code', '</html>'),
        _sse('spec', json.dumps({'page_type': 'landing'})),
        _sse('plan', 'step 1'),
        _sse('plan', ' step 2'),
        _sse('page_complete', json.dumps({'slug': 'home'})),
        _sse('complete', '<html>done</html>'),
    ]
    monkeypatch.setattr(cli.httpx, 'stream', lambda *args, **kwargs: _FakeStreamResponse(lines))

    result = cli._stream_post('/api/generate', {'prompt': 'x'}, quiet=False)

    assert result['html'] == '<html>done</html>'
    assert result['spec'] == {'page_type': 'landing'}
    assert result['plan'] == 'step 1 step 2'
    assert result['pages'] == [{'slug': 'home'}]
    assert 'code' not in result
    assert '[analysis]' in capsys.readouterr().err

    monkeypatch.setattr(
        cli.httpx,
        'stream',
        lambda *args, **kwargs: _FakeStreamResponse([], status_code=500, body=b'boom'),
    )
    with pytest.raises(SystemExit, match=r'Request failed \(500\)'):
        cli._stream_post('/api/generate', {})

    monkeypatch.setattr(
        cli.httpx,
        'stream',
        lambda *args, **kwargs: _FakeStreamResponse([_sse('error', 'provider down')]),
    )
    with pytest.raises(SystemExit, match='Generation failed: provider down'):
        cli._stream_post('/api/generate', {})


def test_cmd_generate_writes_html_and_json(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(
        cli,
        '_stream_post',
        lambda *args, **kwargs: {
            'html': '<html>page</html>',
            'spec': {'page_type': 'landing'},
            'qa': {'score': 90, 'passed': True},
        },
    )
    out = tmp_path / 'page.html'
    args = Namespace(
        prompt='Landing page',
        model=None,
        preset=None,
        plan=False,
        site=False,
        out=str(out),
        out_dir=None,
        json=False,
        quiet=True,
        url=None,
        token=None,
    )

    assert cli._cmd_generate(args) == 0
    assert out.read_text(encoding='utf-8') == '<html>page</html>'
    assert 'QA: score 90' in capsys.readouterr().err

    args.out = None
    args.json = True
    assert cli._cmd_generate(args) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload['html'] == '<html>page</html>'
    assert payload['spec'] == {'page_type': 'landing'}


def test_cmd_generate_site_writes_pages(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(
        cli,
        '_stream_post',
        lambda *args, **kwargs: {
            'site_complete': {
                'pages': [
                    {'slug': 'Home Page', 'html': '<html>home</html>'},
                    {'slug': '', 'html': '<html>second</html>'},
                ]
            },
            'site_plan': {'pages': [{'slug': 'home'}]},
        },
    )
    args = Namespace(
        prompt='Site',
        model=None,
        preset=None,
        plan=False,
        site=True,
        out=None,
        out_dir=str(tmp_path / 'site'),
        json=True,
        quiet=True,
        url=None,
        token=None,
    )

    assert cli._cmd_generate(args) == 0
    assert (tmp_path / 'site' / 'home-page.html').read_text(encoding='utf-8') == '<html>home</html>'
    assert (tmp_path / 'site' / 'page-2.html').read_text(encoding='utf-8') == '<html>second</html>'
    payload = json.loads(capsys.readouterr().out)
    assert payload['pages'] == ['Home Page', '']


def test_cmd_iterate_writes_output_and_json(monkeypatch, tmp_path, capsys):
    source = tmp_path / 'in.html'
    source.write_text('<html>old</html>', encoding='utf-8')
    captured = {}

    def fake_stream_post(path, payload, **kwargs):
        captured['path'] = path
        captured['payload'] = payload
        return {'html': '<html>new</html>', 'qa': {'score': 95}}

    monkeypatch.setattr(cli, '_stream_post', fake_stream_post)
    args = Namespace(
        file=str(source),
        message='Make it blue',
        model=None,
        preset=None,
        plan=False,
        section='hero',
        out=str(tmp_path / 'out.html'),
        json=False,
        quiet=True,
        url=None,
        token=None,
    )

    assert cli._cmd_iterate(args) == 0
    assert captured['path'] == '/api/iterate'
    assert captured['payload']['section_id'] == 'hero'
    assert (tmp_path / 'out.html').read_text(encoding='utf-8') == '<html>new</html>'

    args.out = None
    args.json = True
    assert cli._cmd_iterate(args) == 0
    assert json.loads(capsys.readouterr().out)['qa'] == {'score': 95}


def test_cmd_diff_and_autofix(monkeypatch, tmp_path, capsys):
    old = tmp_path / 'old.html'
    new = tmp_path / 'new.html'
    old.write_text(
        '<html><body><section id="hero"><h1>Old</h1></section></body></html>', encoding='utf-8'
    )
    new.write_text(
        '<html><body><section id="hero"><h1>New</h1></section></body></html>', encoding='utf-8'
    )

    args = Namespace(old=str(old), new=str(new), json=True)
    assert cli._cmd_diff(args) == 0
    assert 'sections' in json.loads(capsys.readouterr().out)

    args.json = False
    assert cli._cmd_diff(args) == 0
    assert 'Sections:' in capsys.readouterr().out

    broken = tmp_path / 'broken.html'
    broken.write_text('<html><body><img src="x.png"></body></html>', encoding='utf-8')
    fix_args = Namespace(file=str(broken), out=str(tmp_path / 'fixed.html'))
    assert cli._cmd_autofix(fix_args) == 0
    assert (tmp_path / 'fixed.html').is_file()
    assert 'Added' in capsys.readouterr().err


def test_http_helpers_handle_success_and_errors(monkeypatch, capsys):
    monkeypatch.setattr(cli.httpx, 'get', lambda *args, **kwargs: _FakeHTTPResponse({'ok': True}))
    args = Namespace(url=None, token=None, json=False)
    assert cli._cmd_http_get(args, '/api/models') == 0
    assert json.loads(capsys.readouterr().out) == {'ok': True}

    monkeypatch.setattr(
        cli.httpx, 'get', lambda *args, **kwargs: _FakeHTTPResponse({'error': 'bad'}, 500)
    )
    assert cli._cmd_http_get(args, '/api/models') == 1
    assert 'bad' in capsys.readouterr().err

    monkeypatch.setattr(
        cli.httpx,
        'get',
        lambda *args, **kwargs: _FakeHTTPResponse({'templates': [{'slug': 'a', 'name': 'A'}]}),
    )
    assert cli._cmd_templates(args) == 0
    assert 'a' in capsys.readouterr().out

    monkeypatch.setattr(cli.httpx, 'post', lambda *args, **kwargs: _FakeHTTPResponse({'id': 1}))
    assert cli._cmd_post(args, '/api/share', {'x': 1}) == 0
    assert json.loads(capsys.readouterr().out) == {'id': 1}

    monkeypatch.setattr(
        cli.httpx, 'post', lambda *args, **kwargs: _FakeHTTPResponse({'error': 'bad'}, 400)
    )
    assert cli._cmd_post(args, '/api/share', {}) == 1
    assert 'bad' in capsys.readouterr().err
