import { lazy, Suspense, useState, useEffect, useCallback, useRef } from 'react';
import { Toaster } from 'react-hot-toast';
import { ChatBubbleLeftRightIcon } from '@heroicons/react/24/outline';
import { useAppStore } from './store/appStore';
import { createSessionId, loadSession, saveSession } from './services/session';
import { getInstanceInfo, unlockInstance } from './services/api';
import { UNAUTHORIZED_EVENT } from './services/instanceAuth';
import { useT } from './i18n';
import { BRAND_COLORS } from './theme';
import Header from './components/Header';
import Topbar from './components/Topbar';
import PromptInput from './components/PromptInput';
import PreviewPanel from './components/PreviewPanel';
import ChatPanel from './components/ChatPanel';
import ProjectSidebar from './components/ProjectSidebar';
import CommandPalette from './components/CommandPalette';
import TokenGate from './components/TokenGate';
import PagesBar from './components/PagesBar';
import PlanSpecPanel from './components/PlanSpecPanel';
import TemplatesGallery from './components/TemplatesGallery';
import QaPanel from './components/QaPanel';
import DesignSystemPanel from './components/DesignSystemPanel';
import ShareDialog from './components/ShareDialog';
import PluginsDialog from './components/PluginsDialog';
import VariantsDialog from './components/VariantsDialog';
import AssetLibrary from './components/AssetLibrary';
import BriefPanel from './components/BriefPanel';
import ContentPanel from './components/ContentPanel';
import OnboardingCard from './components/OnboardingCard';
import { useAutosave } from './hooks/useAutosave';
import { useDeepLinks } from './hooks/useDeepLinks';

// react-syntax-highlighter is heavy (~300kB) — load CodePanel on demand so
// it lands in its own chunk instead of the main bundle.
const CodePanel = lazy(() => import('./components/CodePanel'));

// Landing screen mounts its own autosave-aware header; the workspace mounts
// Topbar (which owns its own useAutosave instance). Never both at once, so
// the debounced save loop never runs twice.
function LandingHeader() {
  const { status } = useAutosave();
  return (
    <Header
      chatOpen={false}
      onChatToggle={() => {}}
      codeOpen={false}
      onCodeToggle={() => {}}
      hasDesign={false}
      saveStatus={status}
    />
  );
}

export default function App() {
  const { t, locale } = useT();
  useDeepLinks();
  const { currentCode, setSessionId, workspaceView, theme } = useAppStore();

  // Keep <html lang> in sync with the UI language for a11y and translation tools.
  useEffect(() => {
    document.documentElement.lang = locale;
  }, [locale]);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  const [chatMobileOpen, setChatMobileOpen] = useState(false);
  const hasDesign = !!currentCode;
  const chatTriggerRef = useRef<HTMLButtonElement>(null);
  const chatAsideRef = useRef<HTMLElement>(null);
  const chatWasOpenRef = useRef(false);

  // Instance-token gate. `checking` renders no app UI at all so no child
  // component fires an API call before we know whether the instance is locked.
  const [authState, setAuthState] = useState<'checking' | 'locked' | 'ready'>('checking');

  useEffect(() => {
    let cancelled = false;
    getInstanceInfo()
      .then((info) => {
        if (cancelled) return;
        setAuthState(info.auth_required && !info.authenticated ? 'locked' : 'ready');
      })
      .catch(() => {
        // Older backends without /api/instance, or a network hiccup: assume
        // the app is usable and let individual requests surface real errors.
        if (!cancelled) setAuthState('ready');
      });
    return () => {
      cancelled = true;
    };
  }, []);

  // Any 401 from the API layer sends the user back to the gate.
  useEffect(() => {
    const onUnauthorized = () => setAuthState('locked');
    window.addEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
    return () => window.removeEventListener(UNAUTHORIZED_EVENT, onUnauthorized);
  }, []);

  // Escape closes the mobile chat overlay.
  useEffect(() => {
    if (!chatMobileOpen) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') setChatMobileOpen(false);
    };
    document.addEventListener('keydown', onKey);
    return () => document.removeEventListener('keydown', onKey);
  }, [chatMobileOpen]);

  // Move focus into the mobile dialog on open and back to its trigger on close.
  useEffect(() => {
    if (chatMobileOpen) {
      chatAsideRef.current?.focus();
    } else if (chatWasOpenRef.current) {
      chatTriggerRef.current?.focus();
    }
    chatWasOpenRef.current = chatMobileOpen;
  }, [chatMobileOpen]);

  // The dialog is modal on mobile: keep Tab inside it while it is open.
  useEffect(() => {
    if (!chatMobileOpen) return;
    const aside = chatAsideRef.current;
    if (!aside) return;
    const onKey = (event: KeyboardEvent) => {
      if (event.key !== 'Tab') return;
      const focusable = Array.from(
        aside.querySelectorAll<HTMLElement>(
          'a[href], button:not([disabled]), textarea:not([disabled]), input:not([disabled]), select:not([disabled]), [tabindex]:not([tabindex="-1"])',
        ),
      ).filter((element) => element.offsetParent !== null);
      if (focusable.length === 0) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (document.activeElement === aside) {
        event.preventDefault();
        (event.shiftKey ? last : first).focus();
        return;
      }
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };
    aside.addEventListener('keydown', onKey);
    return () => aside.removeEventListener('keydown', onKey);
  }, [chatMobileOpen]);

  useEffect(() => {
    const init = async () => {
      // Restore the stored browser session so projects/chat survive reloads.
      const stored = loadSession();
      if (stored) {
        setSessionId(stored);
      } else {
        const sid = createSessionId();
        setSessionId(sid);
        saveSession(sid);
      }
    };

    init();
  }, [setSessionId]);

  const closeChatMobile = useCallback(() => setChatMobileOpen(false), []);

  if (authState === 'checking') {
    return <div className="h-dvh bg-surface-950" aria-busy="true" />;
  }

  if (authState === 'locked') {
    return (
      <div className="h-dvh flex items-center justify-center bg-surface-950 text-surface-100">
        <TokenGate
          onSubmit={async (token) => {
            await unlockInstance(token);
            window.location.reload();
          }}
        />
      </div>
    );
  }

  return (
    <div className="h-dvh flex flex-col bg-surface-950 text-surface-100">
      {/* Darkroom — the world contract.
          1. The room: warm graphite surfaces lit by one safelight.
             Work happens here; nothing performs for the visitor.
          2. One color: safelight red marks action and exposure.
             It is never decoration.
          3. One light surface: the paper. A developed print,
             never a card. Everything else stays in the dark.
          4. Captions: exposure data in mono on the margins —
             versions, timestamps, frame numbers. Measurement.
          5. Motion: frames develop. When an exposure starts it
             flashes into being; the rest stays quiet. */}
      <Toaster
        position="top-right"
        toastOptions={{
          style: {
            background: BRAND_COLORS.surface,
            color: BRAND_COLORS.text,
            border: '1px solid rgba(241,237,230,0.14)',
            borderRadius: '8px',
            fontSize: '14px',
            boxShadow: '0 1px 2px rgba(0,0,0,0.4), 0 12px 40px rgba(0,0,0,0.55)',
          },
          success: {
            iconTheme: {
              primary: BRAND_COLORS.primary,
              secondary: BRAND_COLORS.surface,
            },
          },
          error: {
            iconTheme: {
              primary: BRAND_COLORS.error,
              secondary: BRAND_COLORS.surface,
            },
          },
        }}
      />

      {!hasDesign ? (
        <>
          <LandingHeader />
          <div className="flex-1 flex min-w-0 overflow-hidden">
            <ProjectSidebar />
            <main className="flex-1 flex flex-col min-w-0 overflow-y-auto">
              <div className="w-full max-w-5xl mx-auto px-4 py-10 lg:py-16 flex-1 flex flex-col justify-center space-y-6">
                <OnboardingCard />
                <PromptInput />
              </div>
            </main>
          </div>
        </>
      ) : (
        <>
          <Topbar />

          <div className="flex-1 flex min-w-0 overflow-hidden">
            {/* Chat overlay on mobile, static column on md+ */}
            {chatMobileOpen && (
              <div
                aria-hidden="true"
                className="fixed inset-0 z-40 bg-surface-950/60 md:hidden animate-fade-in"
                onClick={closeChatMobile}
              />
            )}
            <aside
              ref={chatAsideRef}
              role={chatMobileOpen ? 'dialog' : undefined}
              aria-modal={chatMobileOpen ? true : undefined}
              aria-label={t('app.panelAria')}
              tabIndex={chatMobileOpen ? -1 : undefined}
              className={`fixed inset-y-0 left-0 z-50 w-[85vw] max-w-[380px] md:static md:z-auto md:w-[360px] md:max-w-none md:shrink-0 flex-col bg-surface-900 border-r border-line shadow-overlay md:shadow-none ${
                chatMobileOpen ? 'flex animate-slide-in-left' : 'hidden'
              } md:flex`}
            >
              <ChatPanel />
            </aside>

            {/* Canvas area */}
            <main className="flex-1 flex flex-col min-w-0 overflow-hidden">
              <div className="px-3 pt-3">
                <PagesBar />
              </div>
              <PlanSpecPanel />
              <div className="flex-1 min-h-0">
                {workspaceView === 'preview' ? (
                  <PreviewPanel />
                ) : (
                  <Suspense
                    fallback={
                      <div className="flex h-full items-center justify-center">
                        <div className="w-full max-w-sm animate-pulse rounded-md border border-line bg-surface-800 p-4">
                          <div className="mb-3 h-4 w-2/3 rounded bg-surface-700" />
                          <div className="h-40 rounded bg-surface-700/70" />
                        </div>
                      </div>
                    }
                  >
                    <CodePanel />
                  </Suspense>
                )}
              </div>
            </main>
          </div>

          {/* Floating chat trigger on mobile */}
          {!chatMobileOpen && (
            <button
              ref={chatTriggerRef}
              onClick={() => setChatMobileOpen(true)}
              className="fixed bottom-4 left-4 z-40 md:hidden p-3 rounded-full bg-surface-800 border border-line text-surface-200 shadow-overlay hover:text-surface-100 hover:border-line-strong transition-colors focus-ring active:scale-95"
              aria-label={t('app.panelAria')}
            >
              <ChatBubbleLeftRightIcon className="w-5 h-5" />
            </button>
          )}
        </>
      )}

      {/* Global command palette — reachable from the landing screen and the
          workspace alike (Ctrl/Cmd+K). */}
      <CommandPalette />
      <TemplatesGallery />
      <QaPanel />
      <DesignSystemPanel />
      <ShareDialog />
      <PluginsDialog />
      <VariantsDialog />
      <AssetLibrary />
      <BriefPanel />
      <ContentPanel />
    </div>
  );
}
