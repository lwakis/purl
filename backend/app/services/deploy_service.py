"""Static deployment to Netlify and GitHub Pages.

Tokens come from instance settings (``NETLIFY_AUTH_TOKEN``, ``GITHUB_TOKEN``,
``GITHUB_REPO``) so users never paste secrets into the browser. Both functions
accept an optional ``httpx.AsyncClient`` for tests.
"""

from __future__ import annotations

import base64
import io
import re
import zipfile
from urllib.parse import quote

import httpx

from app.config import settings
from app.services.site_service import build_site_files

_ZIP_DATE_TIME = (2026, 1, 1, 0, 0, 0)


class DeployError(Exception):
    """Raised when a deployment provider rejects or fails a request."""


def _site_zip_files(files: dict[str, str]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, date_time=_ZIP_DATE_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, content)
    return buffer.getvalue()


def _site_zip(html: str) -> bytes:
    return _site_zip_files({'index.html': html})


def _site_files(
    html: str,
    pages: list[dict] | None,
    *,
    title: str = '',
    design_system: dict | None = None,
    redirects: list[dict] | None = None,
    include_site_files: bool = False,
) -> dict[str, str]:
    if include_site_files:
        return build_site_files(
            pages or [{'slug': 'home', 'title': title or 'Home', 'html': html, 'is_home': True}],
            title=title or 'Purl site',
            design_system=design_system,
            redirects=redirects,
            current_code=html,
        )
    if not pages:
        return {'index.html': html}
    files: dict[str, str] = {}
    home = next((page for page in pages if page.get('is_home')), pages[0])
    for page in pages:
        slug = str(page.get('slug') or '').strip()
        content = str(page.get('html') or '')
        if not slug or not content.strip():
            continue
        files['index.html' if page is home else f'{slug}.html'] = content
    if 'index.html' not in files:
        files['index.html'] = html
    return files


def _slugify(value: str) -> str:
    slug = re.sub(r'[^a-z0-9]+', '-', value.lower()).strip('-')[:50]
    return slug or 'purl-site'


def _validate_site_id(site_id: str) -> str:
    value = site_id.strip()
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,120}', value):
        raise DeployError('Invalid Netlify site id')
    return value


def _validate_repo(repo: str) -> str:
    value = repo.strip()
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', value):
        raise DeployError('GITHUB_REPO must be in "owner/repo" format')
    return value


async def deploy_netlify(
    html: str,
    title: str,
    *,
    token: str | None = None,
    site_id: str | None = None,
    pages: list[dict] | None = None,
    design_system: dict | None = None,
    redirects: list[dict] | None = None,
    include_site_files: bool = False,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Create (if needed) a Netlify site and deploy a page or a full site."""
    auth = token or settings.netlify_auth_token
    if not auth:
        raise DeployError('NETLIFY_AUTH_TOKEN is not configured')
    headers = {'Authorization': f'Bearer {auth}'}
    owns_client = client is None
    http = client or httpx.AsyncClient(timeout=45.0)
    try:
        if not site_id:
            response = await http.post(
                'https://api.netlify.com/api/v1/sites',
                headers=headers,
                json={'name': _slugify(title)},
            )
            if response.status_code >= 400:
                raise DeployError(f'Netlify site creation failed: {response.status_code}')
            site = response.json()
            site_id = str(site.get('id') or site.get('site_id') or '')
            if not site_id:
                raise DeployError('Netlify did not return a site id')
        safe_site_id = _validate_site_id(site_id)
        response = await http.post(
            f'https://api.netlify.com/api/v1/sites/{quote(safe_site_id, safe="")}/deploys',
            headers={**headers, 'Content-Type': 'application/zip'},
            content=_site_zip_files(
                _site_files(
                    html,
                    pages,
                    title=title,
                    design_system=design_system,
                    redirects=redirects,
                    include_site_files=include_site_files,
                )
            ),
        )
        if response.status_code >= 400:
            raise DeployError(f'Netlify deploy failed: {response.status_code}')
        deploy = response.json()
        url = deploy.get('ssl_url') or deploy.get('url') or deploy.get('deploy_ssl_url') or ''
        return {
            'provider': 'netlify',
            'url': url,
            'site_id': site_id,
            'deploy_id': str(deploy.get('id') or deploy.get('deploy_id') or ''),
        }
    except httpx.HTTPError as exc:
        raise DeployError(f'Netlify request failed: {exc}') from exc
    finally:
        if owns_client:
            await http.aclose()


async def _deploy_github_pages_files(
    http: httpx.AsyncClient,
    headers: dict[str, str],
    base: str,
    repo: str,
    branch: str,
    head_sha: str,
    files: dict[str, str],
) -> str:
    """Commit several files to *branch* in one atomic Git Data API commit."""
    commit_resp = await http.get(f'{base}/repos/{repo}/git/commits/{head_sha}', headers=headers)
    if commit_resp.status_code >= 400:
        raise DeployError(f'GitHub commit lookup failed: {commit_resp.status_code}')
    base_tree = str(commit_resp.json().get('tree', {}).get('sha') or '')
    entries: list[dict] = []
    for path, content in files.items():
        blob_resp = await http.post(
            f'{base}/repos/{repo}/git/blobs',
            headers=headers,
            json={
                'content': base64.b64encode(content.encode('utf-8')).decode('ascii'),
                'encoding': 'base64',
            },
        )
        if blob_resp.status_code >= 400:
            raise DeployError(f'GitHub blob creation failed: {blob_resp.status_code}')
        blob_sha = str(blob_resp.json().get('sha') or '')
        if not blob_sha:
            raise DeployError('GitHub did not return a blob sha')
        entries.append({'path': path, 'mode': '100644', 'type': 'blob', 'sha': blob_sha})
    tree_body: dict = {'tree': entries}
    if base_tree:
        tree_body['base_tree'] = base_tree
    tree_resp = await http.post(f'{base}/repos/{repo}/git/trees', headers=headers, json=tree_body)
    if tree_resp.status_code >= 400:
        raise DeployError(f'GitHub tree creation failed: {tree_resp.status_code}')
    new_tree = str(tree_resp.json().get('sha') or '')
    if not new_tree:
        raise DeployError('GitHub did not return a tree sha')
    new_commit = await http.post(
        f'{base}/repos/{repo}/git/commits',
        headers=headers,
        json={'message': 'Deploy from Purl', 'tree': new_tree, 'parents': [head_sha]},
    )
    if new_commit.status_code >= 400:
        raise DeployError(f'GitHub commit creation failed: {new_commit.status_code}')
    commit_sha = str(new_commit.json().get('sha') or '')
    if not commit_sha:
        raise DeployError('GitHub did not return a commit sha')
    update = await http.patch(
        f'{base}/repos/{repo}/git/refs/heads/{quote(branch, safe="")}',
        headers=headers,
        json={'sha': commit_sha, 'force': False},
    )
    if update.status_code >= 400:
        raise DeployError(f'GitHub branch update failed: {update.status_code}')
    return commit_sha


async def deploy_github_pages(
    html: str,
    *,
    repo: str | None = None,
    token: str | None = None,
    branch: str | None = None,
    pages: list[dict] | None = None,
    title: str | None = None,
    design_system: dict | None = None,
    redirects: list[dict] | None = None,
    include_site_files: bool = False,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Commit *html* (or a full multi-page site) to a GitHub Pages branch."""
    auth = token or settings.github_token
    if not auth:
        raise DeployError('GITHUB_TOKEN is not configured')
    target_repo = _validate_repo(repo or settings.github_repo)
    target_branch = branch or settings.github_pages_branch or 'gh-pages'
    headers = {
        'Authorization': f'Bearer {auth}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    base = 'https://api.github.com'
    owns_client = client is None
    http = client or httpx.AsyncClient(timeout=45.0)
    try:
        repo_resp = await http.get(f'{base}/repos/{target_repo}', headers=headers)
        if repo_resp.status_code >= 400:
            raise DeployError(f'GitHub repo lookup failed: {repo_resp.status_code}')
        repo_info = repo_resp.json()
        default_branch = str(repo_info.get('default_branch') or 'main')

        ref_resp = await http.get(
            f'{base}/repos/{target_repo}/git/ref/heads/{quote(target_branch, safe="")}',
            headers=headers,
        )
        head_sha = ''
        if ref_resp.status_code == 404:
            default_ref = await http.get(
                f'{base}/repos/{target_repo}/git/ref/heads/{quote(default_branch, safe="")}',
                headers=headers,
            )
            if default_ref.status_code >= 400:
                raise DeployError(f'GitHub branch lookup failed: {default_ref.status_code}')
            sha = str(default_ref.json().get('object', {}).get('sha') or '')
            if not sha:
                raise DeployError('GitHub did not return a base commit')
            create_ref = await http.post(
                f'{base}/repos/{target_repo}/git/refs',
                headers=headers,
                json={'ref': f'refs/heads/{target_branch}', 'sha': sha},
            )
            if create_ref.status_code >= 400 and create_ref.status_code != 422:
                raise DeployError(f'GitHub branch creation failed: {create_ref.status_code}')
            head_sha = sha
        elif ref_resp.status_code >= 400:
            raise DeployError(f'GitHub branch lookup failed: {ref_resp.status_code}')
        else:
            head_sha = str(ref_resp.json().get('object', {}).get('sha') or '')

        if not head_sha:
            raise DeployError('GitHub did not return a base commit')

        if pages:
            commit = await _deploy_github_pages_files(
                http,
                headers,
                base,
                target_repo,
                target_branch,
                head_sha,
                _site_files(
                    html,
                    pages,
                    title=title or target_repo.split('/')[-1],
                    design_system=design_system,
                    redirects=redirects,
                    include_site_files=include_site_files,
                ),
            )
            owner = target_repo.split('/')[0]
            name = target_repo.split('/')[1]
            url = (
                f'https://{owner}.github.io/'
                if name.lower() == f'{owner.lower()}.github.io'
                else f'https://{owner}.github.io/{name}/'
            )
            return {
                'provider': 'github_pages',
                'url': url,
                'repo': target_repo,
                'branch': target_branch,
                'commit': commit,
                'pages': len(
                    _site_files(
                        html,
                        pages,
                        title=title or target_repo.split('/')[-1],
                        design_system=design_system,
                        redirects=redirects,
                        include_site_files=include_site_files,
                    )
                ),
            }

        existing = await http.get(
            f'{base}/repos/{target_repo}/contents/index.html',
            headers=headers,
            params={'ref': target_branch},
        )
        body: dict = {
            'message': 'Deploy from Purl',
            'content': base64.b64encode(html.encode('utf-8')).decode('ascii'),
            'branch': target_branch,
        }
        if existing.status_code == 200:
            sha = existing.json().get('sha')
            if sha:
                body['sha'] = sha
        put = await http.put(
            f'{base}/repos/{target_repo}/contents/index.html', headers=headers, json=body
        )
        if put.status_code >= 400:
            raise DeployError(f'GitHub commit failed: {put.status_code}')
        commit = put.json().get('commit', {}).get('sha', '')
        owner = target_repo.split('/')[0]
        name = target_repo.split('/')[1]
        if name.lower() == f'{owner.lower()}.github.io':
            url = f'https://{owner}.github.io/'
        else:
            url = f'https://{owner}.github.io/{name}/'
        return {
            'provider': 'github_pages',
            'url': url,
            'repo': target_repo,
            'branch': target_branch,
            'commit': commit,
        }
    except httpx.HTTPError as exc:
        raise DeployError(f'GitHub request failed: {exc}') from exc
    finally:
        if owns_client:
            await http.aclose()


async def rollback_netlify(
    site_id: str,
    deploy_id: str,
    *,
    token: str | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Restore a previous Netlify deploy."""
    auth = token or settings.netlify_auth_token
    if not auth:
        raise DeployError('NETLIFY_AUTH_TOKEN is not configured')
    safe_site_id = _validate_site_id(site_id)
    safe_deploy_id = _validate_site_id(deploy_id)
    headers = {'Authorization': f'Bearer {auth}'}
    owns_client = client is None
    http = client or httpx.AsyncClient(timeout=45.0)
    try:
        response = await http.post(
            f'https://api.netlify.com/api/v1/sites/{quote(safe_site_id, safe="")}/deploys/{quote(safe_deploy_id, safe="")}/restore',
            headers=headers,
        )
        if response.status_code >= 400:
            raise DeployError(f'Netlify rollback failed: {response.status_code}')
        payload = response.json() if response.content else {}
        url = payload.get('ssl_url') or payload.get('url') or payload.get('deploy_ssl_url') or ''
        return {
            'provider': 'netlify',
            'url': url,
            'site_id': safe_site_id,
            'deploy_id': str(payload.get('id') or payload.get('deploy_id') or safe_deploy_id),
        }
    except httpx.HTTPError as exc:
        raise DeployError(f'Netlify request failed: {exc}') from exc
    finally:
        if owns_client:
            await http.aclose()


async def rollback_github_pages(
    repo: str,
    branch: str,
    commit_sha: str,
    *,
    token: str | None = None,
    client: httpx.AsyncClient | None = None,
) -> dict:
    """Point a GitHub Pages branch back at a previous commit."""
    auth = token or settings.github_token
    if not auth:
        raise DeployError('GITHUB_TOKEN is not configured')
    target_repo = _validate_repo(repo)
    target_branch = branch or settings.github_pages_branch or 'gh-pages'
    if not commit_sha.strip():
        raise DeployError('No commit recorded for this deployment')
    headers = {
        'Authorization': f'Bearer {auth}',
        'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    owns_client = client is None
    http = client or httpx.AsyncClient(timeout=45.0)
    try:
        response = await http.patch(
            f'https://api.github.com/repos/{target_repo}/git/refs/heads/{quote(target_branch, safe="")}',
            headers=headers,
            json={'sha': commit_sha, 'force': True},
        )
        if response.status_code >= 400:
            raise DeployError(f'GitHub rollback failed: {response.status_code}')
        owner, name = target_repo.split('/', 1)
        url = (
            f'https://{owner}.github.io/'
            if name.lower() == f'{owner.lower()}.github.io'
            else f'https://{owner}.github.io/{name}/'
        )
        return {
            'provider': 'github_pages',
            'url': url,
            'repo': target_repo,
            'branch': target_branch,
            'commit': commit_sha,
        }
    except httpx.HTTPError as exc:
        raise DeployError(f'GitHub request failed: {exc}') from exc
    finally:
        if owns_client:
            await http.aclose()
