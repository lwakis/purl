import { useState, useEffect, useRef, useCallback } from 'react';
import {
  ComputerDesktopIcon,
  ExclamationTriangleIcon,
  PencilSquareIcon,
  DocumentTextIcon,
  ArrowDownTrayIcon,
  PlayIcon,
  ShieldCheckIcon,
  XMarkIcon,
} from '@heroicons/react/24/outline';
import toast from 'react-hot-toast';
import { useAppStore } from '../store/appStore';
import type { PreviewSize, SelectedElement } from '../types';
import { useGeneration } from '../hooks/useGeneration';
import GenerationProgress from './GenerationProgress';
import ErrorAlert from './ErrorAlert';
import ElementInspector from './ElementInspector';
import VisualEditorPanel from './VisualEditorPanel';
import ReviewOverlay from './ReviewOverlay';
import PresentationMode from './PresentationMode';
import {
  exportPresentation,
  exportPresentationDeck,
  patchElement,
  reorderSections,
  saveProjectVersion,
} from '../services/api';
import { useT } from '../i18n';
import {
  PREVIEW_ERROR_GUARD,
  PREVIEW_ERROR_MAX_VISIBLE,
  appendPreviewError,
  parsePreviewError,
  type PreviewError,
} from '../utils/previewErrorGuard';

const PREVIEW_SIZES: { value: PreviewSize; width: string }[] = [
  { value: 'desktop', width: '100%' },
  { value: 'tablet', width: '768px' },
  { value: 'mobile', width: '375px' },
];

// Injected at the end of every preview document. The iframe is sandboxed
// without allow-same-origin, so a plain link click navigates the iframe
// itself — most sites refuse to render inside a frame (X-Frame-Options) and
// the preview goes blank. The guard runs on the capture phase, before the
// generated page's own handlers:
//   - in-page anchors (#...) and explicit target="_blank" links pass through;
//   - absolute http(s) links open in a real tab (sandbox needs allow-popups);
//   - everything else is blocked and reported to the host for a toast.
const NAVIGATION_GUARD = `<script>
(function () {
  'use strict';
  var absolute = /^(https?:)?\\/\\//i;
  document.addEventListener('click', function (e) {
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    if (!node || !node.closest) { return; }
    var link = node.closest('a[href]');
    if (!link) { return; }
    var href = link.getAttribute('href') || '';
    if (!href) {
      e.preventDefault();
      return;
    }
    if (href.charAt(0) === '#' || link.getAttribute('target')) { return; }
    e.preventDefault();
    e.stopPropagation();
    if (absolute.test(href)) {
      window.open(href, '_blank', 'noopener');
      try {
        window.parent.postMessage({ type: 'purl:navigation', href: href, blocked: false }, '*');
      } catch (err) {}
    } else {
      try {
        window.parent.postMessage({ type: 'purl:navigation', href: href, blocked: true }, '*');
      } catch (err) {}
    }
  }, true);
})();
</script>`;

// Select-mode guard: armed by the host via postMessage, highlights hovered
// elements and reports the clicked one back. PRIMARY_HEX is the safelight
// accent (tailwind primary-500).
const SELECT_GUARD = `<script>
(function () {
  'use strict';
  var active = false;
  var current = null;
  var PRIMARY_HEX = '#F06A52';

  function clearHighlight() {
    if (current) {
      current.style.outline = '';
      current.style.outlineOffset = '';
      current = null;
    }
  }

  function buildSelector(el) {
    var tag = el.tagName.toLowerCase();
    if (el.id) { return tag + '#' + el.id; }
    var classes = Array.prototype.slice.call(el.classList || []).filter(function (c) {
      return c.indexOf('__purl') !== 0;
    });
    if (classes.length) { return tag + '.' + classes.join('.'); }
    var parent = el.parentNode;
    var n = 1;
    if (parent && parent.children) {
      for (var i = 0; i < parent.children.length; i++) {
        var child = parent.children[i];
        if (child === el) { break; }
        if (child.tagName === el.tagName) { n++; }
      }
    }
    return tag + ':nth-of-type(' + n + ')';
  }

  window.addEventListener('message', function (e) {
    var data = e.data;
    if (!data || data.type !== 'purl:select-toggle') { return; }
    active = !!data.active;
    document.body.style.cursor = active ? 'crosshair' : '';
    clearHighlight();
  });

  document.addEventListener('mouseover', function (e) {
    if (!active) { return; }
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    if (!node || node === document.documentElement || node === document.body) { return; }
    clearHighlight();
    current = node;
    current.style.outline = '2px solid ' + PRIMARY_HEX;
    current.style.outlineOffset = '1px';
  });

  document.addEventListener('mouseout', function (e) {
    if (!active || !current) { return; }
    var to = e.relatedTarget;
    if (!to || !current.contains(to)) { clearHighlight(); }
  });

  document.addEventListener('click', function (e) {
    if (!active) { return; }
    e.preventDefault();
    e.stopPropagation();
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    if (!node || node === document.documentElement || node === document.body) { return; }
    var el = node;
    var classes = Array.prototype.slice.call(el.classList || []).filter(function (c) {
      return c.indexOf('__purl') !== 0;
    });
    var computed = window.getComputedStyle(el);
    var sectionEl = el.closest ? el.closest('[data-purl-section]') : null;
    var rect = el.getBoundingClientRect();
    var info = {
      tag: el.tagName.toLowerCase(),
      id: el.id || null,
      classes: classes,
      text: (el.textContent || '').trim().slice(0, 200),
      selector: buildSelector(el),
      outerHTML: (el.outerHTML || '').slice(0, 4000),
      alt: el.getAttribute('alt'),
      tabIndex: el.getAttribute('tabindex'),
      styles: {
        color: computed.color,
        'background-color': computed.backgroundColor,
        'font-size': computed.fontSize,
        'font-weight': computed.fontWeight,
        'font-family': computed.fontFamily,
        padding: computed.padding,
        margin: computed.margin,
        'border-radius': computed.borderRadius,
        'text-align': computed.textAlign,
        'line-height': computed.lineHeight
      },
      rect: { width: Math.round(rect.width), height: Math.round(rect.height) },
      sectionId: sectionEl ? (sectionEl.getAttribute('data-purl-section') || sectionEl.id || null) : null
    };
    clearHighlight();
    active = false;
    document.body.style.cursor = '';
    try {
      window.parent.postMessage({ type: 'purl:selected', element: info }, '*');
    } catch (err) {}
  }, true);
})();
</script>`;

const EDIT_GUARD = `<script>
(function () {
  'use strict';
  var active = false;
  var editing = null;
  var dragId = null;
  var a11yActive = false;
  var PRIMARY_HEX = '#F06A52';
  function buildSelector(el) {
    var tag = el.tagName.toLowerCase();
    if (el.id) { return tag + '#' + el.id; }
    var classes = Array.prototype.slice.call(el.classList || []).filter(function (c) {
      return c.indexOf('__purl') !== 0;
    });
    if (classes.length) { return tag + '.' + classes.join('.'); }
    var parent = el.parentNode;
    var n = 1;
    if (parent && parent.children) {
      for (var i = 0; i < parent.children.length; i++) {
        var child = parent.children[i];
        if (child === el) { break; }
        if (child.tagName === el.tagName) { n++; }
      }
    }
    return tag + ':nth-of-type(' + n + ')';
  }
  function sectionOf(el) {
    return el && el.closest ? el.closest('[data-purl-section]') : null;
  }
  function isLocked(el) {
    var section = sectionOf(el);
    return !!(section && section.getAttribute('data-purl-locked') === 'true');
  }
  function applyLocked(ids) {
    var locked = {};
    (ids || []).forEach(function (id) { locked[id] = true; });
    var sections = document.querySelectorAll('[data-purl-section]');
    for (var i = 0; i < sections.length; i++) {
      var id = sections[i].getAttribute('data-purl-section');
      if (locked[id]) {
        sections[i].setAttribute('data-purl-locked', 'true');
        sections[i].style.outline = '2px dashed ' + PRIMARY_HEX;
        sections[i].style.outlineOffset = '-2px';
      } else {
        sections[i].removeAttribute('data-purl-locked');
        sections[i].style.outline = '';
        sections[i].style.outlineOffset = '';
      }
    }
  }
  function syncDraggable() {
    var sections = document.querySelectorAll('[data-purl-section]');
    for (var i = 0; i < sections.length; i++) {
      sections[i].setAttribute('draggable', active ? 'true' : 'false');
    }
  }
  function finishEdit() {
    if (!editing) { return; }
    var el = editing;
    editing = null;
    el.removeAttribute('contenteditable');
    el.style.outline = '';
    var text = (el.textContent || '').trim();
    try {
      window.parent.postMessage({ type: 'purl:edit-text', selector: buildSelector(el), text: text }, '*');
    } catch (err) {}
  }
  function startEdit(el) {
    if (editing) { finishEdit(); }
    editing = el;
    el.setAttribute('contenteditable', 'true');
    el.style.outline = '2px solid ' + PRIMARY_HEX;
    el.focus();
    try { document.execCommand('selectAll', false, null); } catch (err) {}
    el.addEventListener('blur', finishEdit, { once: true });
    el.addEventListener('keydown', function (ev) {
      if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); el.blur(); }
      if (ev.key === 'Escape') { el.blur(); }
    });
  }
  window.addEventListener('message', function (e) {
    var data = e.data;
    if (!data) { return; }
    if (data.type === 'purl:edit-toggle') {
      active = !!data.active;
      document.body.style.cursor = active ? 'text' : '';
      if (!active) { finishEdit(); }
      syncDraggable();
    }
    if (data.type === 'purl:locked-sections') { applyLocked(data.ids || []); }
    if (data.type === 'purl:locate') {
      var locateTarget = null;
      try { locateTarget = document.querySelector(data.selector); } catch (err) {}
      if (locateTarget) {
        var locateRect = locateTarget.getBoundingClientRect();
        var locateWidth = Math.max(document.documentElement.scrollWidth, window.innerWidth, 1);
        var locateHeight = Math.max(document.documentElement.scrollHeight, window.innerHeight, 1);
        var locateX = ((locateRect.left + window.scrollX + locateRect.width / 2) / locateWidth) * 100;
        var locateY = ((locateRect.top + window.scrollY + locateRect.height / 2) / locateHeight) * 100;
        try { window.parent.postMessage({ type: 'purl:located', selector: data.selector, x: Math.max(0, Math.min(100, locateX)), y: Math.max(0, Math.min(100, locateY)) }, '*'); } catch (err) {}
      } else {
        try { window.parent.postMessage({ type: 'purl:located', selector: data.selector, x: 50, y: 50 }, '*'); } catch (err) {}
      }
    }
    if (data.type === 'purl:highlight') {
      var highlightTarget = null;
      try { highlightTarget = document.querySelector(data.selector); } catch (err) {}
      if (highlightTarget) {
        try { highlightTarget.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (err) {}
        highlightTarget.style.outline = '2px solid ' + PRIMARY_HEX;
        highlightTarget.style.outlineOffset = '2px';
        setTimeout(function () {
          if (highlightTarget) { highlightTarget.style.outline = ''; highlightTarget.style.outlineOffset = ''; }
        }, 1800);
      }
    }
    if (data.type === 'purl:a11y-toggle') {
      a11yActive = !!data.active;
      applyA11y();
    }
    if (data.type === 'purl:design-preview') {
      var style = document.getElementById('purl-live-tokens');
      if (!data.css) {
        if (style) { style.remove(); }
        return;
      }
      if (!style) {
        style = document.createElement('style');
        style.id = 'purl-live-tokens';
        (document.head || document.documentElement).appendChild(style);
      }
      style.textContent = data.css;
    }
  });
  function parseRgb(value) {
    var match = String(value || '').match(/rgba?\\((\\d+),\\s*(\\d+),\\s*(\\d+)(?:,\\s*([\\d.]+))?\\)/);
    if (!match) { return null; }
    return { r: Number(match[1]), g: Number(match[2]), b: Number(match[3]), a: match[4] === undefined ? 1 : Number(match[4]) };
  }
  function luminance(rgb) {
    var channels = [rgb.r, rgb.g, rgb.b].map(function (v) {
      var c = v / 255;
      return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4);
    });
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
  }
  function contrast(a, b) {
    var l1 = luminance(a);
    var l2 = luminance(b);
    return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
  }
  function effectiveBackground(el) {
    var node = el;
    while (node && node.nodeType === 1) {
      var bg = parseRgb(window.getComputedStyle(node).backgroundColor);
      if (bg && bg.a > 0.05) { return bg; }
      node = node.parentElement;
    }
    return { r: 255, g: 255, b: 255, a: 1 };
  }
  function clearA11y() {
    var marked = document.querySelectorAll('[data-purl-a11y]');
    for (var i = 0; i < marked.length; i++) {
      marked[i].style.outline = '';
      marked[i].style.outlineOffset = '';
      marked[i].removeAttribute('data-purl-a11y');
      marked[i].removeAttribute('data-purl-a11y-reason');
    }
    var badge = document.getElementById('purl-a11y-badge');
    if (badge) { badge.remove(); }
  }
  function markA11y(el, reason, counts) {
    if (!el || el.hasAttribute('data-purl-a11y')) { return; }
    el.setAttribute('data-purl-a11y', '1');
    el.setAttribute('data-purl-a11y-reason', reason);
    el.style.outline = '2px solid ' + PRIMARY_HEX;
    el.style.outlineOffset = '2px';
    counts[reason] = (counts[reason] || 0) + 1;
  }
  function applyA11y() {
    clearA11y();
    if (!a11yActive) { return; }
    var counts = {};
    var images = document.querySelectorAll('img');
    for (var i = 0; i < images.length; i++) {
      if (!images[i].hasAttribute('alt')) { markA11y(images[i], 'Missing alt', counts); }
    }
    var controls = document.querySelectorAll('a, button');
    for (var j = 0; j < controls.length; j++) {
      var control = controls[j];
      var name = (control.textContent || '').trim() || control.getAttribute('aria-label') || control.getAttribute('title');
      if (!name) { markA11y(control, 'Missing accessible name', counts); }
    }
    var fields = document.querySelectorAll('input, select, textarea');
    for (var k = 0; k < fields.length; k++) {
      var field = fields[k];
      if (field.type === 'hidden') { continue; }
      var labelled = field.getAttribute('aria-label') || field.getAttribute('aria-labelledby') || field.getAttribute('title') || (field.labels && field.labels.length > 0);
      if (!labelled) { markA11y(field, 'Missing label', counts); }
    }
    var textNodes = document.querySelectorAll('h1, h2, h3, h4, p, a, button, li');
    for (var m = 0; m < textNodes.length && m < 200; m++) {
      var textEl = textNodes[m];
      if (!(textEl.textContent || '').trim()) { continue; }
      var style = window.getComputedStyle(textEl);
      var fg = parseRgb(style.color);
      if (!fg) { continue; }
      var bg = effectiveBackground(textEl);
      if (contrast(fg, bg) < 4.5) { markA11y(textEl, 'Low contrast', counts); }
    }
    var total = 0;
    var parts = [];
    Object.keys(counts).forEach(function (key) { total += counts[key]; parts.push(key + ': ' + counts[key]); });
    var badge = document.createElement('div');
    badge.id = 'purl-a11y-badge';
    badge.textContent = total ? 'A11y · ' + total + ' · ' + parts.join(' · ') : 'A11y · no issues';
    badge.style.cssText = 'position:fixed;right:12px;bottom:12px;z-index:2147483647;padding:8px 12px;border-radius:8px;background:#1A1917;color:#F1EDE6;font:12px/1.4 system-ui,sans-serif;border:1px solid rgba(241,237,230,.2);box-shadow:0 8px 24px rgba(0,0,0,.35);max-width:320px';
    document.body.appendChild(badge);
  }
  document.addEventListener('click', function (e) {
    if (!active) { return; }
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    if (!node || node === document.documentElement || node === document.body) { return; }
    if (editing && editing.contains(node)) { return; }
    e.preventDefault();
    e.stopPropagation();
    if (isLocked(node)) { return; }
    var target = node.closest('h1,h2,h3,h4,h5,h6,p,span,a,li,button,label,figcaption,blockquote,td,th') || node;
    if (isLocked(target)) { return; }
    startEdit(target);
  }, true);
  document.addEventListener('dragstart', function (e) {
    if (!active) { return; }
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    var section = sectionOf(node);
    if (!section) { return; }
    if (section.getAttribute('data-purl-locked') === 'true') { e.preventDefault(); return; }
    dragId = section.getAttribute('data-purl-section');
    try {
      e.dataTransfer.setData('text/plain', dragId);
      e.dataTransfer.effectAllowed = 'move';
    } catch (err) {}
  });
  document.addEventListener('dragover', function (e) {
    if (active && dragId) { e.preventDefault(); }
  });
  document.addEventListener('drop', function (e) {
    if (!active || !dragId) { return; }
    e.preventDefault();
    var node = e.target;
    while (node && node.nodeType !== 1) { node = node.parentNode; }
    var targetSection = sectionOf(node);
    if (!targetSection) { dragId = null; return; }
    var targetId = targetSection.getAttribute('data-purl-section');
    if (!targetId || targetId === dragId) { dragId = null; return; }
    var sections = Array.prototype.slice.call(document.querySelectorAll('[data-purl-section]'));
    var ids = sections.map(function (s) { return s.getAttribute('data-purl-section'); });
    var movedId = dragId;
    var from = ids.indexOf(movedId);
    var to = ids.indexOf(targetId);
    dragId = null;
    if (from < 0 || to < 0) { return; }
    ids.splice(from, 1);
    ids.splice(to, 0, movedId);
    try {
      window.parent.postMessage({ type: 'purl:section-reorder', order: ids }, '*');
    } catch (err) {}
  });
})();
</script>`;

const PREVIEW_CSP =
  "default-src 'none'; style-src 'unsafe-inline' https://fonts.googleapis.com; " +
  'font-src https://fonts.gstatic.com data:; img-src data: https: blob:; ' +
  "script-src 'unsafe-inline'; connect-src 'none'; form-action 'none'";

function injectPreviewCsp(html: string): string {
  const meta = `<meta http-equiv="Content-Security-Policy" content="${PREVIEW_CSP}">`;
  if (/<head[^>]*>/i.test(html)) {
    return html.replace(/<head[^>]*>/i, (match) => match + meta);
  }
  if (/<body[^>]*>/i.test(html)) {
    return html.replace(/<html[^>]*>/i, (match) => match + '<head>' + meta + '</head>');
  }
  return meta + html;
}

function sectionBoundaryCount(code: string): number {
  return (code.match(/<\/(section|header|footer|main|nav|body)>/gi) || []).length;
}

export default function PreviewPanel() {
  const {
    currentCode,
    isGenerating,
    previewSize,
    previewRefreshKey,
    generationError,
    setGenerationError,
    selectMode,
    setSelectMode,
    setSelectedElement,
    selectedElement,
    qaReport,
    setQaPanelOpen,
    editMode,
    setEditMode,
    reviewMode,
    setReviewMode,
    setContentOpen,
    reviewComments,
    lockedSections,
    currentProject,
    activePageSlug,
    pages,
    upsertPage,
    commitCode,
  } = useAppStore();
  const { t } = useT();
  const { iterate } = useGeneration();
  // The frame the preview actually renders. While a stream is running, the
  // preview advances section by section (when a new closing section boundary
  // arrives) instead of reloading on every chunk; when the stream settles the
  // final document is committed once.
  const [displayCode, setDisplayCode] = useState(currentCode);
  // Runtime errors reported by the error guard inside the preview. Distinct
  // messages only, bounded: this is a caption for the failure, not a log.
  const [previewErrors, setPreviewErrors] = useState<PreviewError[]>([]);
  const [presentationBusy, setPresentationBusy] = useState<'png' | 'pdf' | 'deck' | null>(null);
  const [a11yOverlay, setA11yOverlay] = useState(false);
  const [presentationOpen, setPresentationOpen] = useState(false);
  const iframeRef = useRef<HTMLIFrameElement>(null);

  const persistVisualCode = useCallback(
    (code: string, message: string) => {
      commitCode(code);
      if (currentProject) {
        saveProjectVersion(currentProject.id, code, message).catch(() => {});
      }
      if (activePageSlug) {
        const page = pages.find((item) => item.slug === activePageSlug);
        if (page) upsertPage({ ...page, html: code });
      }
    },
    [commitCode, currentProject, activePageSlug, pages, upsertPage],
  );

  useEffect(() => {
    if (!isGenerating) {
      if (currentCode !== displayCode) setDisplayCode(currentCode);
      return;
    }
    if (!currentCode) return;
    const nextBoundaries = sectionBoundaryCount(currentCode);
    const prevBoundaries = sectionBoundaryCount(displayCode);
    if (nextBoundaries > prevBoundaries) {
      const timer = setTimeout(() => setDisplayCode(currentCode), 200);
      return () => clearTimeout(timer);
    }
  }, [currentCode, isGenerating, displayCode]);

  // A fresh frame is a clean slate: errors travelling with the previous
  // document must not linger over the one that just developed.
  useEffect(() => {
    setPreviewErrors([]);
  }, [displayCode, previewRefreshKey]);

  // Reports from the navigation guard inside the preview iframe. Relative
  // links that match a page of a multi-page project switch the active page
  // instead of being blocked; everything else keeps the old toast behaviour.
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      const data = e.data as { type?: unknown; href?: unknown; blocked?: unknown } | null;
      if (!data || data.type !== 'purl:navigation' || typeof data.href !== 'string') return;
      if (data.blocked) {
        const store = useAppStore.getState();
        const cleaned = data.href
          .replace(/^\.?\//, '')
          .replace(/\.html?$/i, '')
          .replace(/#.*$/, '')
          .replace(/\/$/, '');
        const target = store.pages.find((page) => page.slug === cleaned);
        if (target) {
          const currentSlug = store.activePageSlug;
          if (currentSlug) {
            const current = store.pages.find((page) => page.slug === currentSlug);
            if (current) store.upsertPage({ ...current, html: store.currentCode });
          }
          store.setActivePageSlug(target.slug);
          store.setCurrentCode(target.html, { resetHistory: true });
          return;
        }
        toast(t('preview.linkBlocked'));
      } else {
        toast.success(t('preview.linkOpened'));
      }
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, [t]);

  // Runtime-error reports from the error guard inside the preview iframe.
  // Shaped like every other guard report; malformed payloads are dropped.
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      const error = parsePreviewError(e.data);
      if (!error) return;
      setPreviewErrors((prev) => appendPreviewError(prev, error));
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, []);

  // Arm/disarm the select guard inside the preview iframe. The sandbox has no
  // allow-same-origin, so the guard is driven purely by postMessage; re-send
  // whenever the frame reloads (new code or a refresh bump) so an armed mode
  // survives a reload.
  useEffect(() => {
    const iframe = iframeRef.current;
    if (!iframe) return;
    iframe.contentWindow?.postMessage({ type: 'purl:select-toggle', active: selectMode }, '*');
  }, [selectMode, previewRefreshKey, displayCode]);

  // Arm/disarm visual editing and sync locked sections into the frame.
  useEffect(() => {
    const iframe = iframeRef.current;
    if (!iframe) return;
    iframe.contentWindow?.postMessage({ type: 'purl:edit-toggle', active: editMode }, '*');
    iframe.contentWindow?.postMessage({ type: 'purl:locked-sections', ids: lockedSections }, '*');
  }, [editMode, lockedSections, previewRefreshKey, displayCode]);

  useEffect(() => {
    const iframe = iframeRef.current;
    if (!iframe) return;
    iframe.contentWindow?.postMessage({ type: 'purl:a11y-toggle', active: a11yOverlay }, '*');
  }, [a11yOverlay, previewRefreshKey, displayCode]);

  const syncPreviewGuards = useCallback(() => {
    const iframe = iframeRef.current;
    if (!iframe) return;
    iframe.contentWindow?.postMessage({ type: 'purl:select-toggle', active: selectMode }, '*');
    iframe.contentWindow?.postMessage({ type: 'purl:edit-toggle', active: editMode }, '*');
    iframe.contentWindow?.postMessage({ type: 'purl:locked-sections', ids: lockedSections }, '*');
    iframe.contentWindow?.postMessage({ type: 'purl:a11y-toggle', active: a11yOverlay }, '*');
  }, [selectMode, editMode, lockedSections, a11yOverlay]);

  // Deterministic visual edits reported by the edit guard.
  useEffect(() => {
    const onMessage = async (e: MessageEvent) => {
      const data = e.data as {
        type?: unknown;
        selector?: unknown;
        text?: unknown;
        order?: unknown;
      } | null;
      if (!data) return;
      if (data.type === 'purl:edit-text' && typeof data.selector === 'string') {
        const text = typeof data.text === 'string' ? data.text : '';
        try {
          const patched = await patchElement(currentCode, data.selector, { text });
          persistVisualCode(patched, `Edit ${data.selector}`);
          toast.success(t('visual.applied'));
        } catch (err) {
          toast.error(err instanceof Error ? err.message : t('visual.failed'));
        }
        return;
      }
      if (
        data.type === 'purl:section-reorder' &&
        Array.isArray(data.order) &&
        data.order.every((item): item is string => typeof item === 'string')
      ) {
        try {
          const code = await reorderSections(currentCode, data.order);
          persistVisualCode(code, 'Reorder sections');
          toast.success(t('visual.reordered'));
        } catch (err) {
          toast.error(err instanceof Error ? err.message : t('visual.failed'));
        }
      }
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, [currentCode, persistVisualCode, t]);

  // Reports from the select guard inside the preview iframe.
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      const data = e.data as { type?: unknown; element?: unknown } | null;
      if (!data || data.type !== 'purl:selected') return;
      const el = data.element as SelectedElement | null;
      if (!el || typeof el !== 'object') return;
      if (typeof el.tag !== 'string' || typeof el.selector !== 'string') return;
      if (typeof el.text !== 'string' || !Array.isArray(el.classes)) return;
      const selected: SelectedElement = {
        tag: el.tag,
        id: typeof el.id === 'string' ? el.id : null,
        classes: el.classes.filter((c): c is string => typeof c === 'string'),
        text: el.text,
        selector: el.selector,
      };
      if (typeof el.outerHTML === 'string') selected.outerHTML = el.outerHTML;
      if (typeof el.alt === 'string' || el.alt === null) selected.alt = el.alt;
      if (typeof el.tabIndex === 'string' || el.tabIndex === null) selected.tabIndex = el.tabIndex;
      if (el.styles && typeof el.styles === 'object') {
        selected.styles = Object.fromEntries(
          Object.entries(el.styles as Record<string, unknown>).filter(
            (entry): entry is [string, string] => typeof entry[1] === 'string',
          ),
        );
      }
      if (el.rect && typeof el.rect === 'object') {
        const rect = el.rect as { width?: unknown; height?: unknown };
        selected.rect = {
          width: typeof rect.width === 'number' ? rect.width : 0,
          height: typeof rect.height === 'number' ? rect.height : 0,
        };
      }
      if (typeof el.sectionId === 'string') selected.sectionId = el.sectionId;
      setSelectedElement(selected);
      setSelectMode(false);
      toast.success(t('chat.elementSelected'));
    };
    window.addEventListener('message', onMessage);
    return () => window.removeEventListener('message', onMessage);
  }, [setSelectedElement, setSelectMode, t]);

  const selectedSize = PREVIEW_SIZES.find((s) => s.value === previewSize) || PREVIEW_SIZES[0];

  const visibleErrors = previewErrors.slice(0, PREVIEW_ERROR_MAX_VISIBLE);
  const overflowCount = previewErrors.length - visibleErrors.length;

  // The fix is just another iteration: describe the failure in the same voice
  // the chat uses and let the normal stream produce a new frame. Clear the
  // banner at once — the banner must not sit over the print it just asked for,
  // and the settled frame resets the collected errors anyway.
  const handleFixError = useCallback(() => {
    if (!previewErrors.length || isGenerating) return;
    const message = visibleErrors.map((error) => error.message).join('\n');
    iterate(t('preview.errorFixMessage', { message }));
    setPreviewErrors([]);
  }, [previewErrors, visibleErrors, isGenerating, iterate, t]);

  const handlePresentation = async (format: 'png' | 'pdf') => {
    if (!currentCode || presentationBusy) return;
    setPresentationBusy(format);
    try {
      const blob = await exportPresentation(currentCode, format);
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = url;
      anchor.download = `presentation.${format}`;
      anchor.click();
      URL.revokeObjectURL(url);
      toast.success(t('preview.exported'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('preview.exportFailed'));
    } finally {
      setPresentationBusy(null);
    }
  };

  const handlePresentationDeck = async () => {
    if (!currentCode || presentationBusy) return;
    setPresentationBusy('deck');
    try {
      const deckPages =
        pages.length > 0
          ? pages.map((page) => ({
              title: page.title,
              html: page.slug === activePageSlug ? currentCode : page.html,
            }))
          : [{ title: currentProject?.name || 'Page', html: currentCode }];
      const blob = await exportPresentationDeck(deckPages);
      const url = URL.createObjectURL(blob);
      const anchor = document.createElement('a');
      anchor.href = url;
      anchor.download = 'presentation-deck.pdf';
      anchor.click();
      URL.revokeObjectURL(url);
      toast.success(t('preview.deckExported'));
    } catch (err) {
      toast.error(err instanceof Error ? err.message : t('preview.exportFailed'));
    } finally {
      setPresentationBusy(null);
    }
  };

  return (
    <div className="flex flex-col h-full animate-fade-in">
      {generationError && (
        <div className="mb-2">
          <ErrorAlert message={generationError} onDismiss={() => setGenerationError(null)} />
        </div>
      )}

      <GenerationProgress />

      {displayCode && !isGenerating && (
        <div className="flex items-center justify-between gap-2 px-3 py-1.5 border-b border-line bg-surface-900">
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => setEditMode(!editMode)}
              aria-pressed={editMode}
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs border transition-colors focus-ring ${
                editMode
                  ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                  : 'bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
              }`}
            >
              <PencilSquareIcon className="w-3.5 h-3.5" />
              {editMode ? t('visual.done') : t('visual.edit')}
            </button>
            <button
              type="button"
              onClick={() => setReviewMode(!reviewMode)}
              aria-pressed={reviewMode}
              className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md text-xs border transition-colors focus-ring ${
                reviewMode
                  ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                  : 'bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
              }`}
            >
              {t('review.toggle')}
              {reviewComments.length > 0 && (
                <span className="font-mono text-[10px]">{reviewComments.length}</span>
              )}
            </button>
            <button
              type="button"
              onClick={() => setA11yOverlay((value) => !value)}
              aria-pressed={a11yOverlay}
              title={t('preview.a11yOverlay')}
              aria-label={`A11y — ${t('preview.a11yOverlay')}`}
              className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border transition-colors focus-ring ${
                a11yOverlay
                  ? 'bg-primary-600/20 border-primary-500/50 text-primary-300'
                  : 'bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong'
              }`}
            >
              <ShieldCheckIcon className="w-3.5 h-3.5" />
              A11y
            </button>
            <button
              type="button"
              onClick={() => setContentOpen(true)}
              title={t('content.open')}
              aria-label={t('content.open')}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong focus-ring"
            >
              <DocumentTextIcon className="w-3.5 h-3.5" />
              {t('content.open')}
            </button>
            <button
              type="button"
              onClick={() => void handlePresentation('png')}
              disabled={presentationBusy !== null}
              title={t('preview.exportPng')}
              aria-label={t('preview.exportPng')}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              <ArrowDownTrayIcon className="w-3.5 h-3.5" />
              PNG
            </button>
            <button
              type="button"
              onClick={() => void handlePresentation('pdf')}
              disabled={presentationBusy !== null}
              title={t('preview.exportPdf')}
              aria-label={t('preview.exportPdf')}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              <ArrowDownTrayIcon className="w-3.5 h-3.5" />
              PDF
            </button>
            <button
              type="button"
              onClick={() => void handlePresentationDeck()}
              disabled={presentationBusy !== null}
              title={t('preview.exportDeck')}
              aria-label={`${t('preview.deck')} — ${t('preview.exportDeck')}`}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong disabled:opacity-40 focus-ring"
            >
              <ArrowDownTrayIcon className="w-3.5 h-3.5" />
              {t('preview.deck')}
            </button>
            <button
              type="button"
              onClick={() => setPresentationOpen(true)}
              title={t('preview.present')}
              aria-label={t('preview.present')}
              className="inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs border bg-surface-800 border-line text-surface-400 hover:text-surface-100 hover:border-line-strong focus-ring"
            >
              <PlayIcon className="w-3.5 h-3.5" />
            </button>
          </div>
          {editMode && (
            <span className="text-[11px] text-surface-500 truncate">{t('visual.hint')}</span>
          )}
          {reviewMode && (
            <span className="text-[11px] text-surface-500 truncate">{t('review.hint')}</span>
          )}
        </div>
      )}

      <div id="purl-preview-stage" className="flex-1 relative bg-surface-900 overflow-hidden">
        <div className="absolute inset-0 flex flex-col overflow-auto">
          <div className="flex-1 flex items-center justify-center">
            {displayCode ? (
              <div
                style={{ maxWidth: selectedSize.width }}
                className="relative w-full h-full min-h-[300px] bg-paper shadow-canvas overflow-hidden"
              >
                <iframe
                  ref={iframeRef}
                  key={previewRefreshKey}
                  srcDoc={
                    injectPreviewCsp(displayCode) +
                    NAVIGATION_GUARD +
                    SELECT_GUARD +
                    EDIT_GUARD +
                    PREVIEW_ERROR_GUARD
                  }
                  onLoad={syncPreviewGuards}
                  sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"
                  title={t('preview.iframeTitle')}
                  data-testid="preview-iframe"
                  className="w-full h-full"
                  style={{ minHeight: '300px' }}
                />
                <ReviewOverlay />
              </div>
            ) : (
              <div className="text-center">
                <div className="w-16 h-16 mx-auto mb-4 rounded-2xl bg-surface-800 flex items-center justify-center">
                  <ComputerDesktopIcon className="w-8 h-8 text-surface-400" />
                </div>
                <p className="text-surface-400 text-sm">{t('preview.emptyTitle')}</p>
                <p className="text-surface-400 text-xs mt-1">{t('preview.emptySubtitle')}</p>
              </div>
            )}
          </div>
        </div>

        {selectMode && (
          <div className="absolute top-3 left-1/2 -translate-x-1/2 z-10 bg-surface-800/95 border border-line rounded-full px-3 py-1.5 text-xs text-surface-300 pointer-events-none">
            {t('chat.selectElementHint')}
          </div>
        )}

        {isGenerating && displayCode && (
          <div className="absolute top-3 left-3 z-10 flex items-center gap-1.5 bg-surface-800/90 px-3 py-1.5 rounded-full pointer-events-none">
            <span className="loading-dot" />
            <span className="loading-dot" />
            <span className="loading-dot" />
          </div>
        )}

        {qaReport && !isGenerating && (
          <button
            type="button"
            onClick={() => setQaPanelOpen(true)}
            className={`absolute top-3 left-3 z-10 inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs border focus-ring ${
              qaReport.passed
                ? 'bg-surface-800/95 border-line text-surface-200 hover:border-line-strong'
                : 'bg-surface-800/95 border-status-error/50 text-surface-100 hover:border-status-error'
            }`}
          >
            <span className="font-mono">{t('qa.badge', { score: qaReport.score })}</span>
            <span className="text-surface-400">
              {qaReport.passed
                ? t('qa.passed')
                : t('qa.issueCount', { count: qaReport.issues.length })}
            </span>
          </button>
        )}

        {editMode && !isGenerating && <VisualEditorPanel />}

        {selectedElement && !isGenerating && <ElementInspector />}

        {/* Failure report from inside the frame: a caption pinned to the
            bottom of the stage, never covering the print. It stays above the
            generating overlay so a known fault remains visible (and readable)
            while its fix develops. */}
        {previewErrors.length > 0 && (
          <div className="absolute bottom-3 left-3 right-3 z-20 flex justify-center pointer-events-none">
            <div
              role="status"
              aria-live="polite"
              className="pointer-events-auto w-full max-w-md rounded-lg bg-surface-800 border border-line border-l-2 border-l-status-error/50 px-3.5 py-3 shadow-overlay animate-slide-up"
            >
              <div className="flex items-start gap-2.5">
                <ExclamationTriangleIcon
                  className="w-4 h-4 mt-0.5 flex-shrink-0 text-status-error"
                  aria-hidden="true"
                />
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-medium text-surface-100">{t('preview.errorTitle')}</p>
                  <ul className="mt-1 space-y-0.5">
                    {visibleErrors.map((error) => (
                      <li
                        key={error.message}
                        title={error.message}
                        className="font-mono text-[11px] leading-snug text-surface-300 truncate"
                      >
                        {error.message}
                      </li>
                    ))}
                  </ul>
                  {overflowCount > 0 && (
                    <p className="exposure-label mt-1.5 text-surface-500">
                      {t('preview.errorMore', { count: overflowCount })}
                    </p>
                  )}
                </div>
                <div className="flex items-center gap-1.5 flex-shrink-0">
                  <button
                    type="button"
                    onClick={handleFixError}
                    disabled={isGenerating}
                    className="inline-flex items-center px-2.5 py-1.5 rounded-md text-xs font-medium bg-primary-600 text-white border border-transparent shadow-cta hover:bg-primary-700 active:scale-[0.98] transition-colors focus-ring disabled:bg-surface-800 disabled:text-surface-500 disabled:border-line disabled:shadow-none disabled:cursor-not-allowed"
                  >
                    {t('preview.errorFix')}
                  </button>
                  <button
                    type="button"
                    onClick={() => setPreviewErrors([])}
                    aria-label={t('preview.errorDismiss')}
                    className="p-1.5 rounded-md bg-surface-900 border border-line text-surface-300 hover:text-surface-100 hover:border-line-strong transition-colors focus-ring"
                  >
                    <XMarkIcon className="w-4 h-4" aria-hidden="true" />
                  </button>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
      {presentationOpen && displayCode && (
        <PresentationMode
          code={displayCode}
          title={currentProject?.name || t('preview.iframeTitle')}
          onClose={() => setPresentationOpen(false)}
        />
      )}
    </div>
  );
}
