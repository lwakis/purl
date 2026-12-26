# Purl

**🌐 Язык:** [English](README.md) | Русский

Открытый AI-генератор дизайнов. Введите промпт и получите готовую HTML/CSS/JS страницу: она стримится в реальном времени и отображается в sandboxed iframe. Дорабатывайте результат в чате, пока он не станет таким, как нужно. По духу похож на Vercel v0 и Lovable, но его можно разместить у себя.

[![CI](https://img.shields.io/github/actions/workflow/status/lwakis/purl/ci.yml)](https://github.com/lwakis/purl/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/tag/lwakis/purl?sort=semver)](https://github.com/lwakis/purl/releases)
[![Stars](https://img.shields.io/github/stars/lwakis/purl)](https://github.com/lwakis/purl/stargazers)
[![Last commit](https://img.shields.io/github/last-commit/lwakis/purl)](https://github.com/lwakis/purl/commits/main)
![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-%3E%3D3.13-3776AB)
![React](https://img.shields.io/badge/react-19-61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688)
![Docker](https://img.shields.io/badge/docker-compose-2496ED)
![Mock mode](https://img.shields.io/badge/mock%20mode-runs%20without%20API%20key-6B7280)

## Содержание

[Скриншоты](#скриншоты) · [Быстрый старт](#быстрый-старт) · [Как это работает](#как-это-работает) · [Архитектура](#архитектура) · [Стек](#технологический-стек) · [Структура проекта](#структура-проекта) · [Переменные окружения](#переменные-окружения) · [Обзор API](#обзор-api) · [CLI](#cli) · [MCP-сервер](#mcp-сервер) · [GitHub Action](#github-action) · [Eval-харнесс](#eval-харнесс) · [Тестирование](#тестирование-и-линтинг) · [Устранение неполадок](#устранение-неполадок) · [FAQ](#faq) · [Участие в разработке](#участие-в-разработке) · [Дорожная карта](#дорожная-карта) · [Безопасность](#безопасность) · [Лицензия](#лицензия)

Дизайн со скоростью мысли. Purl превращает текстовое описание в работающую веб-страницу: лендинг, дашборд, форму регистрации, страницу с ценами. Бэкенд собирает системный промпт, стримит генерацию в браузер через Server-Sent Events, а фронтенд отображает результат в sandboxed iframe. Дорабатывайте результат в чате — проекты сохраняются автоматически, а каждая итерация попадает в историю версий.

<p align="center">
  <img src="docs/screenshots/workspace-preview.png" alt="Рабочее пространство Purl: промпт → живой предпросмотр и итерации в чате" width="820">
</p>

Ключевые возможности:

- **От промпта к странице.** Опишите, что нужно, и получите полноценный самодостаточный HTML со встроенными CSS и JS. Рецепт типа страницы (лендинг, дашборд, вход, цены, магазин, редакция) задаёт проверенную структуру секций, а явная планка качества держит типографику, контраст и тексты конкретными. Живой предпросмотр, подсветка синтаксиса в исходнике, копирование и скачивание.
- **Дизайн-бриф и арт-направление.** Структурированный бриф — аудитория, цель, тон, обязательные секции, чего избегать и референсы — хранится в проекте и уходит в каждую генерацию, итерацию, генерацию сайта и вариант секции. Панель «Дизайн-бриф» открывается с лендинга и из рабочего пространства, обязательные секции добавляются в детерминированную спецификацию, заметки мудборда подмешиваются в бриф, а изображения мудборда отправляются как мультимодальные референсы в пределах лимитов вложений.
- **Итерации в чате и цикл «ревью → правка».** «Сделай кнопки крупнее», «переключи на тёмную тему». Purl переписывает страницу, и предпросмотр обновляется. Комментарии-пины на предпросмотре (или на публичной `?review=1`-ссылке) можно отправить в чат по одному через «Исправить в чате» или все открытые сразу через «Исправить открытые (N)»; после успешной итерации комментарии закрываются автоматически.
- **Структурированный пайплайн с QA.** Генерация идёт по этапам план → спецификация → дизайн-система → код → автоматический QA (статические проверки плюс браузерные проверки Playwright/axe-core, битые ссылки/шрифты, performance-бюджет и проектные baseline-скриншоты для визуальной регрессии) → опциональное автоисправление; каждый этап стримится через SSE. Панель QA запускает браузерные проверки, показывает baseline/текущий/diff-скриншоты и позволяет утвердить baseline; детерминированное автоисправление закрывает типовые замечания по доступности и безопасности.
- **Дизайн-критика.** QA включает детерминированную офлайн-критику дизайна — иерархия, типографика, палитра, композиция, адаптивность, CTA и полировка — со score, вердиктом, сильными сторонами, конкретными замечаниями и предложенными исправлениями в панели QA. Замечания несут селекторы элементов, подсвечиваются в предпросмотре и закрепляются комментарием в реальной позиции элемента. Дополнительный вызов LLM не нужен, всё работает и в mock-режиме. Панель дизайн-системы также проверяет контраст пар цветов по WCAG, предлагает курируемые шрифтовые пары, собирает палитру из логотипа, импортирует Figma Variables JSON и ведёт библиотеку компонентов.
- **Варианты секций и библиотека секций.** Сгенерируйте 2–3 альтернативных варианта одной секции и примените сильнейший из инспектора элементов или списка секций визуального редактора. Панель визуального редактора также открывает библиотеку из восьми готовых секций (hero split, features grid, pricing tiers, testimonials, CTA band, FAQ, stats, footer), оформленных токенами проекта и вставляемых в страницу.
- **Панель контента и аудит.** Редактируйте текст страницы как структурированный список заголовков, абзацев, ссылок и кнопок — извлеките текущий контент, измените и примените обратно, не трогая разметку. Аудит контента подсвечивает отсутствующий alt, пустые ссылки/кнопки, слишком длинные заголовки, повторяющиеся CTA и Lorem ipsum.
- **Презентационный экспорт и слой доступности.** Рендер текущей страницы в PNG или PDF, многостраничная PDF-презентация (deck), где каждая секция страницы становится слайдом 1440×900, и полноэкранный режим презентации по секциям с клавиатурной навигацией — из шапки предпросмотра. Слой доступности подсвечивает в предпросмотре отсутствующий alt, поля без подписей, пустые ссылки/кнопки и низкий контраст текста.
- **Бренд-кит, ревью и библиотека секций.** Палитра из референсов мудборда применяется к бренд-киту, комментарии ревью получают важность и категорию, а секции текущей страницы можно сохранять в библиотеку проекта. Импорт дизайн-системы принимает Figma Variables, `tokens.json`, CSS-переменные shadcn и Tailwind config.
- **Многостраничные сайты и дизайн-системы.** Генерация небольшого многостраничного сайта, редактирование страниц по отдельности, копирование секций между страницами и синхронизация общего header/footer на все страницы, извлечение токенов из HTML или публичного URL, фиксация дизайн-системы и бренд-кита проекта и экспорт бандлов Tailwind/shadcn/Figma variables. Встроенный Figma-плагин (`figma-plugin/`) синхронизирует токены в Figma Variables и Paint Styles.
- **Шаблоны, свои пресеты и инспектор элементов.** Стартовые шаблоны, собственные стилевые пресеты, клик по элементу предпросмотра для правки текста/стиля (включая переопределения для планшета и мобильного, состояния hover/focus и alt-текст изображений), перегенерация отдельной секции, undo/redo правок кода и семантический diff по секциям. Проекты можно добавлять в избранное и помечать тегами в боковой панели.
- **Варианты дизайна, ревью и ассеты.** Генерация 2–4 разных направлений из одного брифа с выбором сильнейшего, библиотека ассетов проекта с заменой изображения в один клик и вкладка мудборда с референсами и заметками, визуальный diff версий и handoff-архив (`HANDOFF.md`, `DESIGN.md`, токены, Tailwind, Figma variables, Figma-фреймы, shadcn-тема, страницы, комментарии и ассеты). Figma-плагин импортирует и переменные, и редактируемые фреймы страниц.
- **Экспорт в разные форматы и шаринг.** Экспорт в HTML, React, Vue, Svelte, Astro, Tailwind или бандл Figma/DESIGN.md (с опциональной проверкой реальной сборкой `npm run build`); публичные ссылки на весь сайт или страницу и импорт/экспорт архивов проектов. Деплой, свои домены, quality gate и редактор структуры сайта остаются как дополнительные/self-hosted-инструменты, но не входят в основной дизайн-цикл.
- **Визуальное редактирование и точные итерации.** Клик по тексту в предпросмотре — inline-правка, перетаскивание и порядок секций (в предпросмотре и в панели визуального редактора), блокировка секций от итераций, перенос секций между версиями и страницами и undo/redo детерминированных патчей. Живая панель дизайн-системы редактирует токены, бренд-кит (логотип, палитру из логотипа) и библиотеку компонентов сразу на всех страницах.
- **Проекты с автосохранением.** Работа сохраняется автоматически, как чаты в ИИ-ассистентах — кнопки «Сохранить» нет. У проектов есть история версий: можно откатиться к снимку, продублировать проект или создать ветку от любой версии.
- **Своя модель и вложения.** Выбор провайдера и модели из каталога (`GET /api/models`); каждый провайдер включается своим `*_API_KEY`. Проверка соединения прямо в выборе модели, план-режим («сначала план, потом код»), картинки-вложения до 8 шт / 5 МБ, итерация по выбранному элементу предпросмотра.
- **Стилевые пресеты.** Выберите визуальное направление — Swiss, editorial, brutalist, minimal, warm, playful или retro — чипами на лендинге или компактным пикером в чате рабочего пространства. Пресет добавляет курируемый фрагмент стиля к фиксированному системному промпту; по умолчанию включён Auto, а базовый контракт генерации никогда не заменяется. В mock-режиме каждый пресет рендерит вручную свёрстанную страницу — она есть в [галерее ниже](#стилевые-пресеты).
- **Палитра команд, плагины и темы.** Ctrl/Cmd+K — переключение видов, поиск в коде, копирование, скачивание, смена языка, переключение темы оболочки (Darkroom, Graphite, Amber, Midnight, Daylight, Contrast), открытие плагинов и отмена генерации. Встроенные плагины разделены на дизайн-плагины (Бренд-кит, Шрифтовые пары, Палитра и контраст, Сетка и ритм, Motion-пресеты, Библиотека компонентов, Библиотека иконок и иллюстраций, Формы и запись, Доступность Pro, Конверсия и CTA, E-commerce набор, Контент-студия) и дополнительные плагины запуска (SEO и соцсети, Структурированные данные, Локальный бизнес, PWA и мобильные, Производительность, RTL и локализация, Юридические и cookie); их можно применить к текущему проекту. Пользовательские JSON-бандлы добавляют пресеты, шаблоны, подсказки для промпта и head/body-сниппеты. Хостинг-специфичный Netlify Forms больше не встроенный плагин — он остаётся доступен как пользовательский манифест с postprocess `netlifyforms`. Новичкам помогает onboarding-карточка при первом запуске.
- **Инструменты разработчика.** `purl` CLI, stdio MCP-сервер, GitHub Action для Design QA и eval-харнесс живут рядом с дизайн-платформой для self-hosted и CI-сценариев.
- **Mock-режим.** Без настроенных ключей провайдеров Purl всё равно работает целиком. Отлично подходит для локальной разработки, CI и демо.

## Скриншоты

| Лендинг | Код |
|---|---|
| ![Лендинг с hero-промптом](docs/screenshots/landing.png) | ![Сгенерированный исходник с подсветкой синтаксиса](docs/screenshots/workspace-code.png) |

Итерации в чате — каждое изменение становится версией, к которой можно откатиться:

![Итерация в чате со снапшотами версий](docs/screenshots/chat-iteration.png)

### Визуальная правка, дизайн-система и QA

| Визуальный редактор | Дизайн-система и бренд-кит |
|---|---|
| ![Визуальный редактор со списком секций, блокировкой и переносом](docs/screenshots/visual-editor.png) | ![Панель дизайн-системы с токенами, бренд-китом и экспортом](docs/screenshots/design-system.png) |

| Quality gate и автоисправление | Шаблоны и свои пресеты |
|---|---|
| ![Панель QA со score, quality gate и замечаниями](docs/screenshots/qa-panel.png) | ![Галерея шаблонов со стартовыми и пользовательскими шаблонами](docs/screenshots/templates.png) |

### Многостраничные сайты

![Рабочее пространство многостраничного сайта с вкладками страниц](docs/screenshots/site-workspace.png)

![Редактор структуры сайта со страницами, редиректами и сгенерированными файлами](docs/screenshots/site-structure.png)

Все скриншоты сняты в mock-режиме — без внешних вызовов LLM.

### Стилевые пресеты

Семь визуальных направлений — один и тот же контентный бриф. Mock-режим рендерит эти страницы офлайн: вымышленная кофейная обжарка, пересобранная в раскладке, палитре и типографике каждого пресета. Каждая страница — один самодостаточный HTML-документ.

| [![Пресет Swiss](docs/screenshots/preset-swiss.png)](docs/screenshots/preset-swiss.png) | [![Пресет Editorial](docs/screenshots/preset-editorial.png)](docs/screenshots/preset-editorial.png) | [![Пресет Brutalist](docs/screenshots/preset-brutalist.png)](docs/screenshots/preset-brutalist.png) |
|:---:|:---:|:---:|
| **Swiss** | **Editorial** | **Brutalist** |

| [![Пресет Minimal](docs/screenshots/preset-minimal.png)](docs/screenshots/preset-minimal.png) | [![Пресет Warm](docs/screenshots/preset-warm.png)](docs/screenshots/preset-warm.png) | [![Пресет Playful](docs/screenshots/preset-playful.png)](docs/screenshots/preset-playful.png) |
|:---:|:---:|:---:|
| **Minimal** | **Warm** | **Playful** |

**Retro terminal**

[![Пресет Retro terminal](docs/screenshots/preset-retro.png)](docs/screenshots/preset-retro.png)

## Быстрый старт

### Docker

Purl запускается как один all-in-one контейнер: FastAPI отдаёт собранный SPA на порту 8000, а SQLite хранится в volume по пути `/app/data`. Готовый образ публикуется в GitHub Container Registry, поэтому запустить можно без локальной сборки:

```bash
docker run -d --name purl -p 8000:8000 \
  -v purl-data:/app/data \
  -e LLM_PROVIDER=openai -e OPENAI_API_KEY=sk-... \
  ghcr.io/lwakis/purl:latest
```

Затем откройте http://localhost:8000 (health-проверка на `/health`, документация Swagger на `/docs`).

Если хотите запустить из исходников, склонируйте репозиторий и соберите тот же образ локально через Docker Compose (один сервис `purl`):

```bash
git clone https://github.com/lwakis/purl.git && cd purl
docker compose up --build
```

Защитите доступный извне инстанс bearer-токеном — передайте `INSTANCE_TOKEN` (длинное случайное значение, см. [Переменные окружения](#переменные-окружения)):

```bash
docker run -d --name purl -p 8000:8000 \
  -v purl-data:/app/data \
  -e LLM_PROVIDER=openai -e OPENAI_API_KEY=sk-... \
  -e INSTANCE_TOKEN=$(openssl rand -hex 32) \
  ghcr.io/lwakis/purl:latest
```

API-ключ не требуется. Оставьте все ключи провайдеров пустыми (включая `LLM_API_KEY`), и бэкенд запустится в mock-режиме, генерируя локальный HTML-дизайн без внешних вызовов.

> Образ публикуется при выходе версий для `linux/amd64` и `linux/arm64` с тегами `latest` и semver. Пакеты GHCR по умолчанию **приватные** — чтобы разрешить анонимные загрузки, откройте пакет `purl` в GitHub → ваш профиль → **Packages** и сделайте его публичным (либо сначала выполните `docker login ghcr.io`).

### Локальная разработка

Бэкенд (Python >= 3.13 и [uv](https://docs.astral.sh/uv/)):

```bash
cd backend
cp .env.example .env
uv sync --extra dev
uv run uvicorn app.main:app --reload --port 8000
```

Фронтенд (Node.js >= 22 с npm):

```bash
cd frontend
npm install
npm run dev
```

Dev-сервер Vite работает на порту 5173 и проксирует `/api` на http://localhost:8000, поэтому фронтенд работает как есть. Все варианты конфигурации смотрите в [backend/.env.example](backend/.env.example).

> На Windows используйте PowerShell или Git Bash (обе оболочки выполняют эти команды как есть); в cmd.exe замените `cp` на `copy`.

## Как это работает

Вы вводите промпт. Бэкенд оборачивает промпт в системный промпт, при выбранном пресете дополняя его фрагментом стиля (Auto ничего не добавляет, а базовый контракт генерации никогда не заменяется), стримит запрос в настроенного LLM-провайдера (OpenAI-совместимые эндпоинты или Anthropic, см. пресеты провайдеров ниже) и передаёт ответ в браузер через Server-Sent Events. Системный промпт задаёт явную планку качества дизайна — композицию, типографические пары, сдержанную палитру с контрастом WCAG AA, конкретные тексты и проверки адаптивности/доступности, — а стрим нормализуется в чистый HTML-документ (посторонний текст модели до doctype и ремарки после `</html>` отбрасываются). Фронтенд накапливает стримленный HTML и рендерит его в sandboxed iframe (`sandbox="allow-scripts allow-popups allow-popups-to-escape-sandbox"`, без `allow-same-origin`), так что сгенерированный код никогда не сможет коснуться хост-страницы. Когда вы просите внести изменения, история чата и текущий код отправляются обратно, и цикл повторяется.

## Архитектура

```
┌──────────────────────────────┐
│        Frontend (React)      │
│ prompt · preview iframe ·    │
│ chat · code · projects       │
└──────────────┬───────────────┘
               │ HTTP + SSE (JSON)
┌──────────────▼────────────────┐
│      Backend (FastAPI)        │
│ /api/generate · /api/iterate  │
│ /api/projects · /api/export   │
│ /api/qa · /api/templates      │
└───┬────────────────────┬──────┘
    │                    │
┌───▼────────┐  ┌────────▼─────────┐
│   SQLite   │  │     LLM          │
│ (aiosqlite)│  │   provider:      │
│   projects │  │  OpenAI-compl. · │
│  versions  │  │   Anthropic      │
└────────────┘  └──────────────────┘
in-memory: rate limiter · TTL cache
```

## Технологический стек

| Слой | Технология |
|---|---|
| Фронтенд | React 19, TypeScript 7, Vite 8, Tailwind CSS, zustand, react-syntax-highlighter, self-hosted Inter Tight / JetBrains Mono через Fontsource |
| Бэкенд | Python >= 3.13, FastAPI, SQLAlchemy 2 (async), uvicorn |
| База данных | SQLite через aiosqlite |
| Стриминг | Server-Sent Events (SSE) |
| LLM | Мультипровайдер: OpenAI-совместимые пресеты (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama) + Anthropic, с фолбэком на mock-режим |
| Инструменты | ruff, pytest, vitest, pre-commit, Docker Compose |

## Структура проекта

```
purl/
├── backend/                 # FastAPI service
│   ├── app/
│   │   ├── main.py          # entry point, CORS, health checks
│   │   ├── config.py        # pydantic-settings configuration
│   │   ├── database.py      # async SQLAlchemy engine + ORM models
│   │   ├── models.py        # request/response schemas
│   │   ├── prompts.py       # LLM system prompt
│   │   ├── cli.py           # CLI-команда `purl`
│   │   ├── mcp_server.py    # stdio MCP-сервер для кодинг-агентов
│   │   ├── routers/         # generate, projects, export, qa, share, deploy, templates
│   │   └── services/        # LLM client, pipeline, QA, дизайн-системы, экспорт,
│   │                        #   секции, деплой, шаблоны, mock_presets/
│   ├── evals/               # брифы и eval-харнесс
│   ├── tests/               # pytest + pytest-asyncio
│   ├── .env.example         # environment template
│   └── pyproject.toml       # deps, скрипт `purl`, ruff и pytest config
├── frontend/                # React SPA (Vite)
│   ├── src/
│   │   ├── components/      # рабочее пространство, preview, код, чат, панели, диалоги
│   │   ├── hooks/           # generation, project и deep-link хуки
│   │   ├── i18n/            # переводы ru/en
│   │   ├── services/        # API client, SSE reader и загрузчик проектов
│   │   ├── store/           # zustand state
│   │   ├── styles/          # global CSS
│   │   ├── test/            # vitest setup and helpers
│   │   └── types/           # shared TypeScript types
│   ├── e2e/                 # Playwright: smoke, клавиатура, axe-аудит, визуальные регрессии тем, плагины, варианты, ревью и ассеты
│   ├── qa/                  # скрипты браузерного QA и проверки JSX
│   └── package.json
├── figma-plugin/            # Figma-плагин синхронизации дизайн-системы Purl
├── docs/                    # скриншоты и гайд по Design QA Action
├── .github/actions/         # composite-экшен Design QA
├── .github/workflows/       # CI, Docker, release и Design QA workflows
├── LICENSE                  # MIT
├── docker-compose.yml       # one-command startup
└── .pre-commit-config.yaml  # lint and format hooks
```

## Переменные окружения

Все переменные опциональны; значения по умолчанию лежат в `backend/app/config.py`. Скопируйте `backend/.env.example` в `backend/.env` и настройте под себя.

| Переменная | По умолчанию | Описание |
|---|---|---|
| `LLM_API_KEY` | *(пусто)* | Legacy-ключ для провайдера, выбранного в `LLM_PROVIDER`; никогда не отправляется другому провайдеру. Пустое значение (при отсутствии ключей провайдеров) включает mock-режим. |
| `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, `GROQ_API_KEY`, `DEEPSEEK_API_KEY`, `GEMINI_API_KEY`, `ANTHROPIC_API_KEY`, `CUSTOM_API_KEY` | *(пусто)* | Ключи провайдеров. Провайдер включается в выборе модели только при наличии своего ключа; каждый ключ отправляется только своему провайдеру. Для `CUSTOM_API_KEY` также нужен `LLM_BASE_URL`. |
| `LLM_PROVIDER` | `openai` | Пресет: `openai`, `openrouter`, `groq`, `deepseek`, `gemini`, `ollama`, `anthropic` или `custom` |
| `LLM_BASE_URL` | *(пресет)* | Переопределить базовый URL провайдера (обязательно для `custom`) |
| `LLM_MODEL` | *(пресет)* | Переопределить модель (обязательно для `custom`) |
| `LLM_TEMPERATURE` | `0.7` | Температура сэмплирования |
| `LLM_MAX_TOKENS` | `8192` | Максимум токенов на ответ |
| `DATABASE_URL` | `sqlite+aiosqlite:///./purl.db` | URL async-базы данных для SQLAlchemy |
| `RATE_LIMIT_PER_HOUR` | `100` | Запросы в час на один клиентский IP |
| `CORS_ORIGINS` | `["http://localhost:5173","http://localhost:5174","http://127.0.0.1:5173","http://127.0.0.1:5174","null"]` | Разрешённые CORS-источники (JSON-массив); `null` нужен Figma-плагину |
| `MAX_PROMPT_LENGTH` | `2000` | Максимальная длина промпта в символах |
| `CACHE_TTL_SECONDS` | `86400` | TTL кэша результатов в секундах |
| `INSTANCE_TOKEN` | *(пусто)* | Опциональный bearer-токен; если задан, все маршруты `/api/*` требуют `Authorization: Bearer <token>` (пусто = открытый инстанс) |
| `LLM_FALLBACK_MODEL` | *(пусто)* | Опциональный fallback-LLM в формате `provider:model`, например `openrouter:openai/gpt-4o`, `ollama:llama3.2`, `custom:my-model` |
| `LLM_FALLBACK_API_KEY` | *(пусто)* | Явный ключ fallback; при пустом значении берётся собственный `*_API_KEY` провайдера fallback (`LLM_API_KEY` — только если fallback указывает на `LLM_PROVIDER`; для Ollama не нужен) |
| `LLM_FALLBACK_BASE_URL` | *(пусто)* | Базовый URL fallback; обязателен для `custom`, если не задан `LLM_BASE_URL`, иначе опциональное переопределение |
| `STRUCTURED_PIPELINE` | `true` | Использовать структурированный пайплайн спецификация → дизайн-система → код → QA |
| `QA_ENABLED` | `true` | Запускать автоматический QA после генерации |
| `QA_USE_BROWSER` | `true` | Использовать браузерный QA на Playwright + axe-core, когда доступен |
| `QA_USE_VISION` | `false` | Опциональная критика скриншотов vision-моделью |
| `QA_AUTO_FIX` | `true` | Автоматически исправлять замечания QA одним дополнительным проходом модели |
| `QA_MAX_FIX_ROUNDS` | `1` | Максимум раундов автоисправления |
| `QA_BROWSER_TIMEOUT_SECONDS` | `45` | Таймаут браузерного QA |
| `QA_BASELINE_DIR` | *(пусто)* | Каталог с baseline-скриншотами `desktop.png`/`mobile.png` для визуальной регрессии |
| `SITE_BASE_URL` | *(пусто)* | Публичный базовый URL для `sitemap.xml`, `robots.txt` и OG-метаданных |
| `QA_UPDATE_BASELINE` | `false` | Записывать текущие скриншоты как baseline вместо сравнения |
| `VERIFY_EXPORT_BUILD` | `false` | Запускать `npm install && npm run build` для экспортов фреймворков (также поле `verify_build` в запросе) |
| `MAX_CONTINUATIONS` | `2` | Дополнительные проходы при обрыве ответа модели |
| `MAX_UPLOAD_BYTES` | `2097152` | Максимальный размер загружаемого архива проекта |
| `STATIC_DIR` | *(авто)* | Каталог с собранными ассетами фронтенда, отдаваемый на `/` (автоопределение в репозитории/Docker) |
| `SHARE_BASE_URL` | *(пусто)* | Публичный базовый URL для share-ссылок (по умолчанию — хост запроса) |
| `NETLIFY_AUTH_TOKEN` | *(пусто)* | Токен Netlify для деплоя в один клик |
| `GITHUB_TOKEN`, `GITHUB_REPO`, `GITHUB_PAGES_BRANCH` | *(пусто)*, *(пусто)*, `gh-pages` | Цель деплоя GitHub Pages |
| `TRUST_PROXY_HEADERS` | `false` | Доверять `X-Forwarded-For` / `X-Real-IP` за reverse proxy |

**Ключи провайдеров.** `LLM_API_KEY` остаётся ключом для `LLM_PROVIDER`, поэтому существующие конфигурации с одним ключом продолжают работать. Чтобы переключать провайдеров в выборе модели, задайте каждому его собственный `<PROVIDER>_API_KEY`; провайдеры без ключа показываются отключёнными. Если раньше вы использовали `LLM_API_KEY` для провайдера, отличного от `LLM_PROVIDER`, перенесите ключ в соответствующую переменную — Purl не будет отправлять его другому провайдеру. Fallback на другого провайдера также требует его ключ или явный `LLM_FALLBACK_API_KEY`.

**Токен инстанса.** `INSTANCE_TOKEN` опционален и по умолчанию пуст (открытый инстанс). Если он задан, все маршруты `/api/*` требуют заголовок `Authorization: Bearer <token>`; публичными остаются только `GET /health` и `GET /api/instance`. Веб-интерфейс показывает экран ввода токена, сохраняет его в браузере и отправляет в каждом запросе к API и SSE. Используйте длинное случайное значение (например `openssl rand -hex 32`) и отдавайте инстанс по HTTPS, если он доступен из интернета. Токен — это bearer-секрет, а не шифрование: у кого он есть, у того полный доступ.

**Fallback-провайдер.** Когда основной провайдер падает до начала стриминга контента, Purl один раз повторяет запрос через `LLM_FALLBACK_MODEL`. Повтор происходит только при сетевых ошибках/таймаутах и HTTP 408, 429, 500, 502, 503, 504; ошибки аутентификации и прочие 4xx, а также сбои после начала стриминга показываются как раньше. Fallback пропускается, если он указывает на тот же эндпоинт, что и основной провайдер. Работает для генерации, итераций, улучшения промпта и React-экспорта.

### Фронтенд

Env-переменные фронтенда читаются на этапе сборки (`.env` в `frontend/`, см. [frontend/.env.example](frontend/.env.example)).

| Переменная | По умолчанию | Описание |
|---|---|---|
| `VITE_API_BASE_URL` | *(пусто)* | Базовый URL API для запросов fetch/SSE. Пустое значение означает тот же источник, что у фронтенда (dev-прокси Vite или reverse proxy на production). Задавайте только тогда, когда фронтенд и бэкенд живут на разных источниках. |

## Обзор API

Интерактивная документация доступна по адресу `/docs`, когда бэкенд запущен (FastAPI Swagger UI).

| Метод | Путь | Описание |
|---|---|---|
| GET | `/api/instance` | Публичный bootstrap: `{auth_required, authenticated, version}` |
| GET | `/api/models` | Список доступных LLM-провайдеров и их моделей |
| POST | `/api/models/test` | Проверить соединение с провайдером (учитывает mock-режим) |
| GET | `/api/usage` | Использование токенов за сессию (query `session_id`) |
| GET | `/api/presets` | Список курируемых и пользовательских стилевых пресетов: `id`, локализованные `name`/`description` и `swatch` из 3 цветов (встроенные промпт-фрагменты не раскрываются) |
| GET/POST | `/api/presets/custom` | Список или создание пользовательских стилевых пресетов |
| DELETE | `/api/presets/custom/{slug}` | Удалить пользовательский стилевой пресет |
| POST | `/api/generate` | Сгенерировать дизайн; возвращает SSE-стрим (план, спецификация, дизайн-система, код, QA, исправление) |
| POST | `/api/generate-site` | Сгенерировать многостраничный сайт; SSE-стрим с событиями страниц |
| POST | `/api/iterate` | Доработать существующий код через чат; SSE-стрим |
| POST | `/api/sections/regenerate` | Перегенерировать одну секцию страницы; SSE-стрим |
| POST | `/api/sections/variants` | Сгенерировать 2–3 альтернативных варианта одной секции |
| POST | `/api/sections/library` | Список встроенных шаблонов секций, оформленных токенами проекта |
| POST | `/api/sections/insert` | Вставить шаблон секции в страницу |
| POST | `/api/content/extract` | Извлечь заголовки, абзацы, ссылки и кнопки как структурированный контент |
| POST | `/api/content/apply` | Применить отредактированный контент обратно на страницу |
| POST | `/api/patch` | Детерминированно применить текстовый/стилевой патч к выбранному элементу |
| POST | `/api/sections/reorder` | Детерминированно переставить секции |
| POST | `/api/sections/transfer` | Перенести секцию из одной версии в другую |
| POST | `/api/qa/autofix` | Детерминированно исправить доступность/безопасность |
| POST | `/api/diff` | Сравнить две страницы по секциям (семантический diff) |
| POST | `/api/qa` | Запустить автоматический QA для HTML и вернуть отчёт |
| POST | `/api/design-system/extract` | Извлечь дизайн-токены из HTML или URL |
| POST | `/api/import/url` | Импортировать публичную страницу как стартовую точку |
| POST | `/api/enhance-prompt` | Переписать короткий бриф в более подробную и конкретную спецификацию; возвращает `{prompt}` |
| POST | `/api/export-react` | Скачать текущую страницу как готовый Vite + React-проект (`.zip`) |
| POST | `/api/export` | Экспорт в HTML, React, Vue, Svelte, Astro, Tailwind или бандл Figma/DESIGN.md |
| POST | `/api/export/presentation` | Отрендерить текущую страницу в PNG или PDF (Playwright) |
| GET | `/api/templates` | Список стартовых шаблонов; `GET /api/templates/{slug}` возвращает шаблон с HTML; `POST /api/templates/{slug}/use` создаёт проект |
| GET/PUT | `/api/projects/{id}/design-system` | Получить или обновить дизайн-систему проекта |
| POST | `/api/projects/{id}/design-system/extract` | Извлечь токены из HTML или URL и сохранить в проекте |
| POST | `/api/projects/{id}/design-system/import` | Импортировать Figma Variables / Tokens Studio JSON в дизайн-систему проекта |
| POST | `/api/projects/{id}/design-system/apply` | Применить токены и бренд-кит ко всем страницам |
| GET/PUT | `/api/projects/{id}/quality-gate` | Прочитать или обновить quality gate проекта |
| POST | `/api/projects/{id}/quality-gate/evaluate` | Проверить страницу по quality gate |
| GET/PUT | `/api/projects/{id}/site-structure` | Прочитать или обновить порядок страниц, главную и редиректы |
| GET | `/api/projects/{id}/site-files` | Сгенерированные файлы сайта (`sitemap.xml`, `robots.txt`, `404.html`, favicon, OG, PWA-манифест и иконки) |
| GET | `/api/projects/{id}/site-files.zip` | Скачать архив сайта |
| POST | `/api/projects/{id}/pages/reorder` | Переставить страницы |
| POST | `/api/projects/{id}/pages/transfer-section` | Скопировать секцию с одной страницы сайта на другую |
| POST | `/api/projects/{id}/pages/sync-section` | Скопировать общую секцию (например, header/footer) на все страницы |
| GET | `/api/projects/{id}/qa/baselines` | Список сохранённых browser-QA baseline-скриншотов проекта |
| POST | `/api/projects/{id}/qa/browser` | Запустить browser QA и визуальную регрессию; `update_baseline` утверждает новые baseline |
| DELETE | `/api/projects/{id}/qa/baselines` | Сбросить baseline-скриншоты проекта или одной страницы |
| GET/POST | `/api/projects/{id}/domains` | Список или добавление кастомных доменов для share-ссылок |
| POST | `/api/projects/{id}/domains/{domain_id}/verify` | Проверить владение доменом через TXT-запись `_purl.<domain>` |
| DELETE | `/api/projects/{id}/domains/{domain_id}` | Удалить кастомный домен |
| GET | `/api/plugins` | Список пользовательских плагинов и каталог встроенных с состоянием подключения |
| GET | `/api/plugins/example` | Пример манифеста плагина |
| POST | `/api/plugins/install` | Установить пользовательский плагин (пресеты, шаблоны, подсказки, head/body-сниппеты) |
| POST | `/api/plugins/{slug}/enable` | Подключить встроенный или пользовательский плагин |
| POST | `/api/plugins/{slug}/disable` | Отключить плагин и удалить его пресеты/шаблоны |
| DELETE | `/api/plugins/{slug}` | Удалить пользовательский плагин вместе с его пресетами и шаблонами |
| POST | `/api/projects/{id}/plugins/apply` | Применить подключённые плагины ко всем страницам проекта |
| GET | `/api/projects/{id}/design-system/export` | Экспорт дизайн-системы в `design-md`, `tokens`, `tailwind`, `figma` или `shadcn` |
| GET/POST/DELETE | `/api/projects/{id}/messages` | Сохранённые сообщения чата |
| GET/POST | `/api/projects/{id}/pages` | Список или создание страниц многостраничного сайта; `PUT`/`DELETE /api/projects/{id}/pages/{page_id}` обновляет или удаляет страницу |
| POST | `/api/projects/{id}/share` | Создать share-ссылку; публичная страница на `/share/{token}` (ссылка на сайт также отдаёт `/share/{token}/{slug}`) |
| POST | `/api/projects/{id}/versions/{version_id}/preview` | Создать публичную preview-ссылку на версию |
| GET | `/api/projects/{id}/shares` | Список share-ссылок |
| DELETE | `/api/share/{share_id}` | Отозвать share-ссылку |
| POST | `/api/projects/{id}/deploy` | Деплой одной страницы или всех страниц (`all_pages`) в Netlify или GitHub Pages; `force` обходит quality gate |
| POST | `/api/projects/{id}/deployments/{deployment_id}/rollback` | Откатить деплой к сохранённому релизу/коммиту |
| POST | `/api/templates/from-project/{project_id}` | Сохранить страницу проекта как свой шаблон |
| POST | `/api/projects/{id}/save-as-preset` | Сохранить дизайн-систему проекта как стилевой пресет |
| GET | `/api/projects/{id}/deployments` | История деплоев |
| GET | `/api/projects/{id}/export` | Скачать архив проекта (`.zip`) |
| POST | `/api/projects/import` | Импортировать архив проекта |
| GET | `/api/projects` | Список проектов — поддерживает поиск по `q` (имя/промпт), пагинацию `page`/`page_size`; возвращает `{items, total, page, page_size}` |
| POST | `/api/projects` | Создать проект |
| GET | `/api/projects/{id}` | Получить проект |
| PUT | `/api/projects/{id}` | Обновить проект |
| DELETE | `/api/projects/{id}` | Удалить проект и его версии |
| POST | `/api/projects/{id}/duplicate` | Дублировать проект вместе со всеми его версиями |
| GET | `/api/projects/{id}/versions` | Список версий, сначала новые |
| POST | `/api/projects/{id}/versions` | Сохранить новую версию |
| GET | `/api/projects/{id}/versions/{version_id}` | Получить одну версию |
| POST | `/api/projects/{id}/versions/{version_id}/branch` | Создать новый проект — ветку от версии |
| GET | `/health` | Health-проверка — `status`, `version`, `database`, `mock_mode`, `provider` |

### Поток SSE-событий

`/api/generate` стримит `data:` фреймы JSON:

```
analysis → design → plan → spec → design_system → code → qa → repair → complete
```

- `analysis` и `design`: сообщения о прогрессе.
- `plan`, `spec`, `design_system`: структурированные события планирования.
- `code`: чанки сгенерированного HTML по мере поступления.
- `qa`: отчёт автоматического QA; `repair` отмечает проход автоисправления.
- `page`: прогресс многостраничного сайта (`/api/generate-site`).
- `complete`: финальный полный HTML-документ.
- `error`: что-то пошло не так.

## CLI

Пакет бэкенда устанавливает команду `purl` (`uv sync` в `backend/`). Локальные команды работают без сервера; HTTP-команды обращаются к запущенному инстансу (`PURL_URL`, по умолчанию `http://localhost:8000`, и опциональный `PURL_TOKEN`).

```bash
cd backend
uv run purl generate "Landing page for a coffee roastery" --preset warm --out index.html
uv run purl generate "Site for a design studio" --site --out-dir ./site
uv run purl iterate index.html "Make the buttons larger" --out index.html
uv run purl qa index.html --fail-on error --report qa.json
uv run purl qa index.html --baseline ./qa-baselines --update-baseline
uv run purl export index.html --format react --out react.zip --verify-build
uv run purl diff old.html new.html --json
uv run purl autofix index.html --out fixed.html
uv run purl site-files 12
uv run purl templates --json
uv run purl share 12 --expires 24
uv run purl deploy 12 --provider netlify --site-id <site-id> --all-pages
```

`purl qa` и `purl export` работают локально без сервера. `purl templates`, `share`, `deploy`, `enhance`, `models` и `presets` вызывают API. Все опции — в `purl <command> --help`.

## MCP-сервер

В Purl есть stdio MCP-сервер без дополнительных зависимостей для кодинг-агентов вроде Claude Code, Cursor или Antigravity:

```json
{
  "mcpServers": {
    "purl": {
      "command": "uv",
      "args": ["run", "--project", "/path/to/purl/backend", "python", "-m", "app.mcp_server"],
      "env": {
        "DATABASE_URL": "sqlite+aiosqlite:////path/to/purl/backend/purl.db"
      }
    }
  }
}
```

Инструменты: `list_templates`, `list_presets`, `generate_page`, `iterate_page`, `regenerate_section`, `patch_element`, `semantic_diff`, `run_qa`, `export_design_system`, `import_url`, `create_share_link` и `get_project`. Сервер использует ту же SQLite-базу и настройки провайдеров, что и бэкенд; передайте ключи провайдеров в блоке `env` (или запускайте из `backend/`, чтобы загрузился его `.env`).

## GitHub Action

Composite-экшен в `.github/actions/design-qa` запускает тот же QA-набор для HTML-файлов в CI. Входные параметры и полный пример workflow — в [docs/design-qa-action.md](docs/design-qa-action.md).

```yaml
- uses: lwakis/purl/.github/actions/design-qa@main
  with:
    path: site/
    fail-on: error
    browser: 'true'
```

## Eval-харнесс

`backend/evals/run_eval.py` прогоняет фиксированный набор брифов через структурированный пайплайн, оценивает каждую страницу через QA и может сравнить с HTML-экспортами конкурентов с помощью слепого LLM-судьи.

```bash
uv run --project backend python backend/evals/run_eval.py --mock --limit 5
uv run --project backend python backend/evals/run_eval.py --html-dir /tmp/purl-eval
uv run --project backend python backend/evals/run_eval.py \
  --compare-dir /path/to/stitch-exports --judge-model openai:gpt-4o
```

Результаты пишутся в `eval-results.json` и `eval-report.md` (переопределяются через `--out` / `--report`); оба файла в `.gitignore`. Файлы конкурентов должны называться `<brief-id>.html` (см. `backend/evals/briefs.json`).

`backend/evals/verify_exports.py` собирает каждый экспорт фреймворка реальной командой `npm install && npm run build`; CI запускает его в job `export-build`.

## Тестирование и линтинг

```bash
# Backend (from backend/)
uv run pytest           # run the test suite
uv run ruff check .     # lint
uv run ruff format .    # format

# Frontend (from frontend/)
npx vitest run          # run the test suite
npm run build           # type-check (tsc -b) and build
npm run test:e2e        # end-to-end smoke, клавиатура, WCAG A/AA,
                        # визуальные регрессии тем, поток плагинов и
                        # варианты/ревью/ассеты (Playwright + axe); сам поднимает
                        # backend (mock) и Vite на :8000/:5173
                        #   first run: npx playwright install chromium
npx playwright test e2e/themes.spec.ts --update-snapshots
                        # перегенерировать скриншоты тем после намеренного изменения UI
PURL_E2E_BACKEND_PORT=8001 PURL_E2E_FRONTEND_PORT=5174 npm run test:e2e
                        # запуск рядом с уже работающими dev-серверами на других портах

# Repo root
pre-commit install             # once, to enable hooks
pre-commit run --all-files     # run all hooks
```

Браузерному QA (`frontend/qa/run-qa.mjs`) и проверке JSX (`frontend/qa/validate-jsx.mjs`) нужны Node и зависимости фронтенда (`npm ci`). Если бэкенд установлен вне репозитория, укажите `PURL_QA_SCRIPT` / `PURL_JSX_VALIDATOR` на эти скрипты; иначе браузерный QA и проверка JSX аккуратно пропускаются. В slim Docker-образе нет Node/Playwright, поэтому браузерный QA и проверка JSX там пропускаются; статический QA продолжает работать.

## Устранение неполадок

**Открываю приложение с другого устройства в сети — ничего не работает.**
По умолчанию CORS разрешает только источники `localhost`. Добавьте источник, с которого открываете приложение, в `CORS_ORIGINS` в `backend/.env` (например `["http://192.168.1.10:5173"]`) и перезапустите бэкенд.

**Порт 5173 или 8000 уже занят.**
Освободите порт или выберите другой: Vite — `npm run dev -- --port 5174` (затем обновите CORS), бэкенд — `--port 8001` (затем задайте `VITE_API_BASE_URL=http://localhost:8001`). В Docker переназначьте порты в `docker-compose.yml`.

**Хочу сбросить всё и начать с нуля.**
Локально: остановите бэкенд и удалите `backend/purl.db`. Docker: `docker compose down -v` удалит volume `purl-data` вместе с базой.

**Генерация мгновенно падает, хотя бэкенд запущен.**
Посмотрите лог бэкенда. Ответ 429 означает, что сработал лимит запросов (`RATE_LIMIT_PER_HOUR`, по умолчанию 100 запросов/час на IP). С настроенным реальным ключом ошибки провайдера показываются в чате сообщением об ошибке.

## FAQ

**Нужен ли API-ключ LLM?**
Нет. Без ключей провайдеров Purl работает в mock-режиме и генерирует настоящие страницы локально — идеально для знакомства, демо и CI. Добавьте ключ, когда нужны результаты боевого качества от реальной модели.

**Куда уходят мои данные?**
Только туда, куда вы сами укажете. Purl self-hosted: проекты и версии лежат в вашем локальном SQLite-файле, а промпты отправляются исключительно в настроенный вами LLM-провайдер. Никакой телеметрии.

**Можно ли использовать коммерчески?**
Да — лицензия MIT, и сгенерированные страницы тоже ваши.

**Чем это отличается от Vercel v0 или Lovable?**
Это хостируемые сервисы; Purl — self-hosted вариант: запуск у себя, свой провайдер и свои ключи, свои данные. Обратная сторона — нет удобства готового хостинга.

**Какие провайдеры и модели поддерживаются?**
Любой OpenAI-совместимый эндпоинт через пресеты (OpenAI, OpenRouter, Groq, DeepSeek, Gemini, Ollama), плюс Anthropic, плюс пресет `custom` для произвольных OpenAI-совместимых URL. Каждый провайдер включается своим `*_API_KEY`; см. таблицу переменных окружения выше.

## Участие в разработке

Баг-репорты, идеи фич и pull request'ы приветствуются. Сначала прочитайте [CONTRIBUTING.md](CONTRIBUTING.md): там про настройку окружения, конвенции коммитов и PR-чеклист. Все взаимодействия в комьюнити следуют нашему [Кодексу поведения](CODE_OF_CONDUCT.md).

## Дорожная карта

Дорожная карта P0–P2 реализована: структурированная генерация с QA и автоисправлением, многостраничные сайты, дизайн-системы, шаблоны, пользовательские пресеты, инспектор элементов, экспорт в разные форматы, шаринг, деплой, MCP-сервер, CLI, GitHub Action и eval-харнесс. Полный план смотрите в [ROADMAP.md](ROADMAP.md). История релизов — в [CHANGELOG.md](CHANGELOG.md).

## Безопасность

Мы серьёзно относимся к безопасности, особенно потому что сгенерированный JavaScript исполняется в браузере. Сообщайте об уязвимостях приватно, никогда не в публичном issue. Подробности в [SECURITY.md](SECURITY.md).

## Лицензия

[MIT](LICENSE) © 2026 Контрибьюторы Purl AI.
