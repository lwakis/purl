"""Edge-case tests for multi-page section operations and plugin application."""


def _page(slug, title, html, order=0, is_home=False):
    return {'slug': slug, 'title': title, 'html': html, 'order': order, 'is_home': is_home}


def _html(section_id, heading):
    return (
        '<!DOCTYPE html><html><body>'
        f'<section data-purl-section="{section_id}"><h1>{heading}</h1></section>'
        '</body></html>'
    )


def _create_site(client, create_project):
    project = create_project(name='Site')
    project_id = project['id']
    for page in (
        _page('home', 'Home', _html('hero', 'Home hero'), 0, True),
        _page('about', 'About', _html('hero', 'About hero'), 1),
        _page('empty', 'Empty', '', 2),
    ):
        resp = client.post(f'/api/projects/{project_id}/pages', json=page)
        assert resp.status_code in (200, 201), resp.text
    return project_id


def test_reorder_pages_ignores_unknown_slugs(client, create_project):
    project_id = _create_site(client, create_project)

    resp = client.post(
        f'/api/projects/{project_id}/pages/reorder',
        json={'slugs': ['about', 'missing', 'home']},
    )

    assert resp.status_code == 200
    pages = {page['slug']: page for page in resp.json()}
    assert pages['about']['order'] == 0
    assert pages['home']['order'] == 2


def test_transfer_section_validation_errors(client, create_project):
    project_id = _create_site(client, create_project)

    same = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={'source_slug': 'home', 'target_slug': 'home', 'section_id': 'hero'},
    )
    assert same.status_code == 400

    missing = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={'source_slug': 'home', 'target_slug': 'missing', 'section_id': 'hero'},
    )
    assert missing.status_code == 404

    empty = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={'source_slug': 'home', 'target_slug': 'empty', 'section_id': 'hero'},
    )
    assert empty.status_code == 400

    bad_section = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={'source_slug': 'home', 'target_slug': 'about', 'section_id': 'missing'},
    )
    assert bad_section.status_code == 400


def test_transfer_section_updates_target_and_home_code(client, create_project):
    project_id = _create_site(client, create_project)

    resp = client.post(
        f'/api/projects/{project_id}/pages/transfer-section',
        json={'source_slug': 'about', 'target_slug': 'home', 'section_id': 'hero'},
    )

    assert resp.status_code == 200
    body = resp.json()
    assert body['target_slug'] == 'home'
    home = next(page for page in body['pages'] if page['slug'] == 'home')
    assert 'About hero' in home['html']
    project = client.get(f'/api/projects/{project_id}').json()
    assert 'About hero' in project['current_code']


def test_sync_section_validation_and_filtering(client, create_project):
    project_id = _create_site(client, create_project)

    missing = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'missing', 'section_id': 'hero'},
    )
    assert missing.status_code == 404

    empty_source = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'empty', 'section_id': 'hero'},
    )
    assert empty_source.status_code == 400

    resp = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'home', 'section_id': 'hero', 'target_slugs': ['about', 'empty']},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body['updated'] == ['about']
    about = next(page for page in body['pages'] if page['slug'] == 'about')
    assert 'Home hero' in about['html']

    bad_section = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'home', 'section_id': 'missing'},
    )
    assert bad_section.status_code == 200
    assert bad_section.json()['updated'] == []


def test_apply_plugins_to_pages_and_current_code(client, create_project):
    project_id = _create_site(client, create_project)

    resp = client.post(f'/api/projects/{project_id}/plugins/apply')
    assert resp.status_code == 200
    body = resp.json()
    assert len(body['pages']) == 3
    assert body['applied'] == []
    assert body['current_code']

    project = create_project(name='No pages', current_code=_html('hero', 'Solo'))
    solo = client.post(f'/api/projects/{project["id"]}/plugins/apply')
    assert solo.status_code == 200
    assert solo.json()['pages'] == []
    assert solo.json()['current_code']


def test_sync_home_code_ignores_empty_home(client, create_project):
    project = create_project(name='Empty home')
    project_id = project['id']
    client.post(
        f'/api/projects/{project_id}/pages',
        json=_page('home', 'Home', '', 0, True),
    )
    client.post(
        f'/api/projects/{project_id}/pages',
        json=_page('about', 'About', _html('hero', 'About'), 1),
    )

    resp = client.post(
        f'/api/projects/{project_id}/pages/sync-section',
        json={'source_slug': 'about', 'section_id': 'hero'},
    )
    assert resp.status_code == 200
    assert resp.json()['updated'] == []
