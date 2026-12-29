"""Share links: create/revoke links and serve shared pages publicly."""

from __future__ import annotations

import json
import re
import secrets
from datetime import UTC, datetime, timedelta
from html import escape as html_escape

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.constants import MAX_SHORT_CATEGORY_LENGTH
from app.database import (
    Project,
    ProjectPage,
    ProjectVersion,
    ReviewComment,
    ShareLink,
    get_db,
)
from app.models import PublicReviewCommentCreate, ShareCreateRequest
from app.routers.projects import _get_project_or_404
from app.services.rate_limiter import rate_limiter
from app.utils import client_ip_from_request

router = APIRouter(prefix='/api', tags=['share'])
public_router = APIRouter(tags=['share'])


def _share_to_dict(link: ShareLink) -> dict:
    base = settings.share_base_url.rstrip('/')
    path = f'/share/{link.token}'
    url = f'{base}{path}' if base else path
    return {
        'id': link.id,
        'token': link.token,
        'project_id': link.project_id,
        'page_id': link.page_id,
        'version_id': link.version_id,
        'site': link.page_id is None and link.version_id is None,
        'url': url,
        'path': path,
        'views': link.views,
        'expires_at': link.expires_at,
        'created_at': link.created_at,
    }


async def _resolve_html(
    db: AsyncSession, project: Project, page_slug: str | None
) -> tuple[str, int | None]:
    if page_slug:
        page = (
            await db.execute(
                select(ProjectPage).where(
                    ProjectPage.project_id == project.id, ProjectPage.slug == page_slug
                )
            )
        ).scalar_one_or_none()
        if page is None:
            raise HTTPException(status_code=404, detail='Page not found')
        return page.html or '', page.id
    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == project.id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    )
    if pages:
        home = next((page for page in pages if page.is_home), pages[0])
        return home.html or '', home.id
    return project.current_code or '', None


@router.post('/projects/{project_id}/share', status_code=201)
async def create_share(
    project_id: int,
    req: ShareCreateRequest | None = None,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a public share link for the project's home page or a chosen page."""
    project = await _get_project_or_404(db, project_id)
    page_slug = req.page_slug if req else None
    version_id = req.version_id if req else None
    if version_id and page_slug:
        raise HTTPException(status_code=422, detail='Choose either page_slug or version_id')
    if version_id:
        version = (
            await db.execute(
                select(ProjectVersion).where(
                    ProjectVersion.id == version_id, ProjectVersion.project_id == project_id
                )
            )
        ).scalar_one_or_none()
        if version is None:
            raise HTTPException(status_code=404, detail='Version not found')
        html = version.code or ''
        page_id = None
    else:
        html, page_id = await _resolve_html(db, project, page_slug)
        if not page_slug:
            page_id = None
    if not html.strip():
        raise HTTPException(status_code=400, detail='Nothing to share yet')
    expires_at = None
    if req and req.expires_in_hours:
        expires_at = datetime.now(UTC) + timedelta(hours=req.expires_in_hours)
    link = ShareLink(
        token=secrets.token_urlsafe(18),
        project_id=project_id,
        page_id=page_id,
        version_id=version_id,
        expires_at=expires_at,
    )
    db.add(link)
    await db.flush()
    await db.refresh(link)
    return _share_to_dict(link)


@router.post('/projects/{project_id}/versions/{version_id}/preview', status_code=201)
async def create_version_preview(
    project_id: int,
    version_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Create a public preview link for one saved version."""
    await _get_project_or_404(db, project_id)
    version = (
        await db.execute(
            select(ProjectVersion).where(
                ProjectVersion.id == version_id, ProjectVersion.project_id == project_id
            )
        )
    ).scalar_one_or_none()
    if version is None:
        raise HTTPException(status_code=404, detail='Version not found')
    if not (version.code or '').strip():
        raise HTTPException(status_code=400, detail='Version has no code')
    link = ShareLink(
        token=secrets.token_urlsafe(18),
        project_id=project_id,
        page_id=None,
        version_id=version_id,
    )
    db.add(link)
    await db.flush()
    await db.refresh(link)
    return _share_to_dict(link)


@router.get('/projects/{project_id}/shares')
async def list_shares(
    project_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List share links for a project."""
    await _get_project_or_404(db, project_id)
    rows = (
        (
            await db.execute(
                select(ShareLink)
                .where(ShareLink.project_id == project_id)
                .order_by(ShareLink.id.desc())
            )
        )
        .scalars()
        .all()
    )
    return [_share_to_dict(row) for row in rows]


@router.delete('/share/{share_id}', status_code=204)
async def delete_share(
    share_id: int,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Revoke a share link."""
    link = await db.get(ShareLink, share_id)
    if link is None:
        raise HTTPException(status_code=404, detail='Share link not found')
    await db.delete(link)
    await db.flush()
    return None


async def _get_share_link(db: AsyncSession, token: str) -> ShareLink:
    link = (
        await db.execute(select(ShareLink).where(ShareLink.token == token))
    ).scalar_one_or_none()
    if link is None:
        raise HTTPException(status_code=404, detail='Share link not found')
    if link.expires_at is not None:
        expires = link.expires_at
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=UTC)
        if expires <= datetime.now(UTC):
            raise HTTPException(status_code=410, detail='Share link expired')
    return link


async def _public_comment_page_slug(
    db: AsyncSession, link: ShareLink, requested: str | None
) -> str:
    if link.version_id:
        return ''
    if link.page_id:
        page = await db.get(ProjectPage, link.page_id)
        return page.slug if page is not None else ''
    slug = (requested or '').strip()
    if not slug:
        return ''
    page = (
        await db.execute(
            select(ProjectPage).where(
                ProjectPage.project_id == link.project_id, ProjectPage.slug == slug
            )
        )
    ).scalar_one_or_none()
    if page is None:
        raise HTTPException(status_code=404, detail='Page not found')
    return slug


def _public_comment_to_dict(comment: ReviewComment) -> dict:
    return {
        'id': comment.id,
        'page_slug': comment.page_slug,
        'x': comment.x,
        'y': comment.y,
        'text': comment.text,
        'author': comment.author,
        'status': comment.status,
        'severity': comment.severity or 'medium',
        'category': comment.category or 'general',
        'created_at': comment.created_at,
    }


@router.get('/share/{token}/comments')
async def list_public_comments(
    token: str,
    page_slug: str | None = Query(None),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """List review comments for a public share link."""
    link = await _get_share_link(db, token)
    stmt = select(ReviewComment).where(ReviewComment.project_id == link.project_id)
    if link.version_id:
        stmt = stmt.where(ReviewComment.page_slug == '')
    elif link.page_id:
        slug = await _public_comment_page_slug(db, link, None)
        stmt = stmt.where(ReviewComment.page_slug == slug)
    elif page_slug is not None:
        stmt = stmt.where(ReviewComment.page_slug == page_slug)
    rows = (await db.execute(stmt.order_by(ReviewComment.created_at.asc()))).scalars().all()
    return {'comments': [_public_comment_to_dict(row) for row in rows]}


@router.post('/share/{token}/comments', status_code=201)
async def create_public_comment(
    token: str,
    req: PublicReviewCommentCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Add a review comment from a public share link."""
    link = await _get_share_link(db, token)
    rate_key = f'share-comment:{client_ip_from_request(request)}'
    result = rate_limiter.check(rate_key, settings.rate_limit_per_hour)
    if not result.allowed:
        raise HTTPException(
            status_code=429,
            detail='Rate limit exceeded. Try again later.',
            headers={'Retry-After': str(int(result.reset_time))},
        )
    page_slug = await _public_comment_page_slug(db, link, req.page_slug)
    comment = ReviewComment(
        project_id=link.project_id,
        page_slug=page_slug,
        x=req.x,
        y=req.y,
        text=req.text.strip(),
        author=req.author.strip() or 'Guest',
        status='open',
        severity=req.severity,
        category=req.category.strip()[:MAX_SHORT_CATEGORY_LENGTH] or 'general',
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return _public_comment_to_dict(comment)


def _rewrite_share_links(html: str, token: str, pages: list[ProjectPage]) -> str:
    """Point generated ``*.html`` navigation links at public share routes."""
    if not pages:
        return html
    home = next((page for page in pages if page.is_home), pages[0])
    targets: dict[str, str] = {}
    for page in pages:
        target = f'/share/{token}' if page.slug == home.slug else f'/share/{token}/{page.slug}'
        targets[f'{page.slug}.html'] = target
        targets[f'/{page.slug}.html'] = target
        targets[f'./{page.slug}.html'] = target
    targets['index.html'] = f'/share/{token}'
    targets['/index.html'] = f'/share/{token}'
    targets['./index.html'] = f'/share/{token}'

    def replace(match: re.Match[str]) -> str:
        quote = match.group(1)
        href = match.group(2)
        path, sep, suffix = href.partition('#')
        query = ''
        if '?' in path:
            path, query = path.split('?', 1)
            query = f'?{query}'
        target = targets.get(path)
        if target is None:
            return match.group(0)
        return f'href={quote}{target}{query}{sep}{suffix}{quote}'

    return re.sub(r'href=(["\'])([^"\']+)\1', replace, html)


_REVIEW_WIDGET = """<style>
.purl-review{position:absolute;left:0;top:0;pointer-events:none;z-index:2147483000;font:14px/1.4 system-ui,sans-serif}
.purl-review-capture{position:absolute;inset:0;pointer-events:none;cursor:crosshair}
.purl-review-pins{position:absolute;inset:0;pointer-events:none}
.purl-review-pin{position:absolute;transform:translate(-50%,-50%);width:26px;height:26px;border-radius:999px;border:2px solid #fff;background:#F06A52;color:#fff;font:600 12px/1 system-ui,sans-serif;cursor:pointer;pointer-events:auto;box-shadow:0 2px 8px rgba(0,0,0,.25)}
.purl-review-toggle{position:fixed;right:16px;bottom:16px;pointer-events:auto;border:0;border-radius:999px;padding:10px 16px;background:#111;color:#fff;font:600 13px/1 system-ui,sans-serif;cursor:pointer;box-shadow:0 6px 24px rgba(0,0,0,.3)}
.purl-review-toggle[aria-pressed="true"]{background:#F06A52}
.purl-review-panel{position:fixed;right:16px;bottom:64px;width:min(320px,calc(100vw - 32px));max-height:min(60vh,480px);overflow:auto;pointer-events:auto;background:#fff;color:#111;border:1px solid #ddd;border-radius:12px;padding:12px;box-shadow:0 12px 40px rgba(0,0,0,.25)}
.purl-review-head{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:6px}
.purl-review-close{border:0;background:transparent;font-size:20px;line-height:1;cursor:pointer;color:#555}
.purl-review-hint{margin:0 0 8px;font-size:12px;color:#555}
.purl-review-list{list-style:none;margin:0 0 8px;padding:0;display:flex;flex-direction:column;gap:4px;font-size:12px}
.purl-review-list li{padding:6px 8px;border-radius:6px;background:#f5f5f5}
.purl-review-form{display:flex;flex-direction:column;gap:6px}
.purl-review-form input,.purl-review-form textarea{width:100%;box-sizing:border-box;border:1px solid #ccc;border-radius:6px;padding:6px 8px;font:inherit;color:#111;background:#fff}
.purl-review-submit{border:0;border-radius:6px;padding:8px 12px;background:#111;color:#fff;font:600 13px/1 system-ui,sans-serif;cursor:pointer}
.purl-review-submit:disabled{opacity:.5}
</style><script>
(function () {
  'use strict';
  var token = __TOKEN__;
  var pageSlug = __PAGE_SLUG__;
  var ru = __RU__;
  var api = '/api/share/' + encodeURIComponent(token) + '/comments';
  var labels = ru ? {
    toggle: 'Комментировать', cancel: 'Отменить', title: 'Комментарии к дизайну',
    hint: 'Нажмите «Комментировать», затем кликните по странице.', clickHint: 'Кликните по месту на странице, чтобы оставить комментарий.',
    name: 'Ваше имя', placeholder: 'Что здесь изменить?', submit: 'Добавить комментарий',
    close: 'Закрыть', guest: 'Гость', pin: 'Комментарий', error: 'Не удалось отправить комментарий.'
  } : {
    toggle: 'Comment', cancel: 'Cancel', title: 'Design comments',
    hint: 'Click Comment, then click anywhere on the page.', clickHint: 'Click a spot on the page to leave a comment.',
    name: 'Your name', placeholder: 'What should change here?', submit: 'Add comment',
    close: 'Close', guest: 'Guest', pin: 'Comment', error: 'Could not send the comment.'
  };
  var comments = [];
  var active = false;
  var pending = null;
  var root = document.createElement('div');
  root.className = 'purl-review';
  root.innerHTML = '<div class="purl-review-capture"></div><div class="purl-review-pins"></div>' +
    '<button type="button" class="purl-review-toggle"></button>' +
    '<section class="purl-review-panel" hidden>' +
    '<div class="purl-review-head"><strong></strong><button type="button" class="purl-review-close">×</button></div>' +
    '<p class="purl-review-hint"></p>' +
    '<ul class="purl-review-list"></ul>' +
    '<form class="purl-review-form">' +
    '<input type="text" class="purl-review-author" maxlength="80" />' +
    '<textarea class="purl-review-text" maxlength="1000" rows="3"></textarea>' +
    '<button type="submit" class="purl-review-submit"></button>' +
    '</form></section>';
  document.body.appendChild(root);
  var capture = root.querySelector('.purl-review-capture');
  var frame = document.getElementById('purl-share-frame');
  var pins = root.querySelector('.purl-review-pins');
  var toggle = root.querySelector('.purl-review-toggle');
  var panel = root.querySelector('.purl-review-panel');
  var head = root.querySelector('.purl-review-head strong');
  var close = root.querySelector('.purl-review-close');
  var hint = root.querySelector('.purl-review-hint');
  var list = root.querySelector('.purl-review-list');
  var form = root.querySelector('.purl-review-form');
  var authorInput = root.querySelector('.purl-review-author');
  var textInput = root.querySelector('.purl-review-text');
  var submit = root.querySelector('.purl-review-submit');
  toggle.textContent = labels.toggle;
  head.textContent = labels.title;
  hint.textContent = labels.hint;
  authorInput.placeholder = labels.name;
  textInput.placeholder = labels.placeholder;
  submit.textContent = labels.submit;
  close.setAttribute('aria-label', labels.close);
  function syncSize() {
    var width = frame ? frame.offsetWidth : document.documentElement.scrollWidth;
    var height = frame ? frame.offsetHeight : document.documentElement.scrollHeight;
    root.style.width = Math.max(width, window.innerWidth) + 'px';
    root.style.height = Math.max(height, window.innerHeight) + 'px';
  }
  function render() {
    pins.innerHTML = '';
    list.innerHTML = '';
    comments.forEach(function (c, i) {
      var pin = document.createElement('button');
      pin.type = 'button';
      pin.className = 'purl-review-pin';
      pin.style.left = c.x + '%';
      pin.style.top = c.y + '%';
      pin.textContent = String(i + 1);
      pin.title = (c.author || '') + ': ' + c.text;
      pin.setAttribute('aria-label', labels.pin + ' ' + (i + 1));
      pin.addEventListener('click', function (ev) { ev.stopPropagation(); openPanel(); });
      pins.appendChild(pin);
      var li = document.createElement('li');
      li.textContent = (c.author || labels.guest) + ': ' + c.text;
      list.appendChild(li);
    });
  }
  function openPanel() { panel.hidden = false; }
  function setActive(next) {
    active = next;
    capture.style.pointerEvents = active ? 'auto' : 'none';
    toggle.setAttribute('aria-pressed', active ? 'true' : 'false');
    toggle.textContent = active ? labels.cancel : labels.toggle;
    hint.textContent = active ? labels.clickHint : labels.hint;
    if (active) openPanel();
  }
  function load() {
    fetch(api + '?page_slug=' + encodeURIComponent(pageSlug))
      .then(function (r) { return r.ok ? r.json() : { comments: [] }; })
      .then(function (data) { comments = data.comments || []; render(); })
      .catch(function () {});
  }
  toggle.addEventListener('click', function () { setActive(!active); });
  close.addEventListener('click', function () { panel.hidden = true; });
  capture.addEventListener('click', function (ev) {
    if (!active) return;
    ev.preventDefault();
    ev.stopPropagation();
    var rect = root.getBoundingClientRect();
    var x = Math.min(100, Math.max(0, ((ev.clientX - rect.left) / Math.max(rect.width, 1)) * 100));
    var y = Math.min(100, Math.max(0, ((ev.clientY - rect.top) / Math.max(rect.height, 1)) * 100));
    pending = { x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10 };
    openPanel();
    textInput.focus();
  });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && active) setActive(false);
  });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var text = (textInput.value || '').trim();
    if (!text) { textInput.focus(); return; }
    var payload = {
      text: text,
      author: (authorInput.value || '').trim() || labels.guest,
      x: pending ? pending.x : 50,
      y: pending ? pending.y : 50,
      page_slug: pageSlug
    };
    submit.disabled = true;
    fetch(api, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    })
      .then(function (r) { if (!r.ok) throw new Error('failed'); return r.json(); })
      .then(function (created) {
        comments.push(created);
        textInput.value = '';
        pending = null;
        setActive(false);
        render();
      })
      .catch(function () { hint.textContent = labels.error; })
      .finally(function () { submit.disabled = false; });
  });
  syncSize();
  window.addEventListener('resize', syncSize);
  window.addEventListener('load', syncSize);
  window.addEventListener('message', function (ev) {
    if (frame && ev.source !== frame.contentWindow) return;
    var data = ev.data;
    if (data && data.type === 'purl:share-height') setTimeout(syncSize, 0);
  });
  load();
})();
</script>"""


def _build_review_widget(html: str, token: str, page_slug: str) -> str:
    ru = bool(re.search(r'<html[^>]*\blang=["\']ru', html, re.IGNORECASE))
    return (
        _REVIEW_WIDGET.replace('__TOKEN__', json.dumps(token))
        .replace('__PAGE_SLUG__', json.dumps(page_slug))
        .replace('__RU__', 'true' if ru else 'false')
    )


_SHARE_HEIGHT_SCRIPT = """<script>
(function () {
  'use strict';
  function send() {
    try {
      var body = document.body;
      var height = Math.max(
        document.documentElement ? document.documentElement.scrollHeight : 0,
        body ? body.scrollHeight : 0
      );
      window.parent.postMessage({ type: 'purl:share-height', height: height }, '*');
    } catch (err) {}
  }
  if (document.readyState === 'complete') send();
  else window.addEventListener('load', send);
  window.addEventListener('resize', send);
  setTimeout(send, 100);
  setTimeout(send, 500);
})();
</script>"""


def _append_share_height_script(html: str) -> str:
    if re.search(r'</body\s*>', html, re.IGNORECASE):
        return re.sub(
            r'</body\s*>',
            lambda match: _SHARE_HEIGHT_SCRIPT + match.group(0),
            html,
            count=1,
            flags=re.IGNORECASE,
        )
    return html + _SHARE_HEIGHT_SCRIPT


_SHARE_WRAPPER_CSP = (
    "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
    "connect-src 'self'; img-src 'self' data:; frame-src 'self'; "
    "base-uri 'none'; frame-ancestors 'self'"
)
_SHARE_RAW_CSP = (
    "default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src https://fonts.gstatic.com data:; img-src https: data: blob:; "
    "script-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; "
    "form-action 'none'; frame-ancestors 'self'; "
    "sandbox allow-scripts allow-popups allow-popups-to-escape-sandbox"
)
_SHARE_SECURITY_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'Referrer-Policy': 'no-referrer',
    'X-Robots-Tag': 'noindex',
    'Cache-Control': 'no-store',
}


def _share_wrapper_html(raw_path: str, review_widget: str = '') -> str:
    safe_path = html_escape(raw_path, quote=True)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Purl share</title>
<style>
html, body {{ margin: 0; padding: 0; min-height: 100%; background: #fff; }}
body {{ position: relative; overflow-x: hidden; }}
#purl-share-frame {{ width: 100%; height: 100vh; border: 0; display: block; }}
</style>
</head>
<body>
<iframe id="purl-share-frame" title="Shared design" sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox" src="{safe_path}"></iframe>
<script>
(function () {{
  var frame = document.getElementById('purl-share-frame');
  if (!frame) return;
  window.addEventListener('message', function (ev) {{
    if (ev.source !== frame.contentWindow) return;
    var data = ev.data;
    if (!data || data.type !== 'purl:share-height' || typeof data.height !== 'number') return;
    var height = Math.max(300, Math.min(100000, Math.ceil(data.height)));
    frame.style.height = height + 'px';
    window.dispatchEvent(new Event('resize'));
  }});
}})();
</script>
{review_widget}
</body>
</html>"""


async def _serve_share(
    token: str,
    slug: str | None,
    db: AsyncSession,
    *,
    review: bool = False,
    raw: bool = False,
) -> HTMLResponse:
    link = await _get_share_link(db, token)

    pages = (
        (
            await db.execute(
                select(ProjectPage)
                .where(ProjectPage.project_id == link.project_id)
                .order_by(ProjectPage.order.asc())
            )
        )
        .scalars()
        .all()
    )
    html = ''
    review_slug = ''
    if link.version_id:
        if slug:
            raise HTTPException(status_code=404, detail='Page not found')
        version = await db.get(ProjectVersion, link.version_id)
        if version is not None:
            html = version.code or ''
    elif link.page_id:
        page = await db.get(ProjectPage, link.page_id)
        if page is not None:
            if slug and slug != page.slug:
                raise HTTPException(status_code=404, detail='Page not found')
            html = page.html or ''
            review_slug = page.slug
    elif slug:
        page = next((item for item in pages if item.slug == slug), None)
        if page is None:
            raise HTTPException(status_code=404, detail='Page not found')
        html = page.html or ''
        review_slug = page.slug
    elif pages:
        home = next((page for page in pages if page.is_home), pages[0])
        html = home.html or ''
        review_slug = home.slug
    if not html and link.version_id:
        raise HTTPException(status_code=404, detail='Shared version is empty')
    if not html:
        project = await db.get(Project, link.project_id)
        if project is not None:
            html = project.current_code or ''
    if not html:
        raise HTTPException(status_code=404, detail='Shared page is empty')
    if link.page_id is None and link.version_id is None and pages:
        html = _rewrite_share_links(html, token, pages)
    if raw:
        return HTMLResponse(
            content=_append_share_height_script(html),
            headers={'Content-Security-Policy': _SHARE_RAW_CSP, **_SHARE_SECURITY_HEADERS},
        )
    widget = _build_review_widget(html, token, review_slug) if review else ''
    link.views = (link.views or 0) + 1
    await db.flush()
    raw_path = f'/share/{token}' + (f'/{slug}' if slug else '') + '?raw=1'
    return HTMLResponse(
        content=_share_wrapper_html(raw_path, widget),
        headers={'Content-Security-Policy': _SHARE_WRAPPER_CSP, **_SHARE_SECURITY_HEADERS},
    )


@public_router.get('/share/{token}')
async def public_share(
    token: str,
    review: bool = Query(False),
    raw: bool = Query(False),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Serve a shared page (or the home page of a shared site)."""
    return await _serve_share(token, None, db, review=review, raw=raw)


@public_router.get('/share/{token}/{slug}')
async def public_share_page(
    token: str,
    slug: str,
    review: bool = Query(False),
    raw: bool = Query(False),
    db: AsyncSession = Depends(get_db),  # noqa: B008
):
    """Serve a non-home page of a site-wide share link."""
    return await _serve_share(token, slug, db, review=review, raw=raw)
