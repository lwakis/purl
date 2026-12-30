import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { TemplateInfo } from '../types';

vi.mock('../services/api', () => ({
  getTemplates: vi.fn(),
  getTemplate: vi.fn(),
  useTemplate: vi.fn(),
  deleteTemplate: vi.fn(),
  saveProjectAsTemplate: vi.fn(),
}));

vi.mock('../services/projectLoader', () => ({
  resetProjectState: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import toast from 'react-hot-toast';
import { getTemplate, getTemplates, useTemplate } from '../services/api';
import TemplatesGallery from './TemplatesGallery';

const designPrompt = JSON.stringify({
  summary: 'Warm editorial landing with a serif display headline.',
  style: { description: 'Cream paper, ink text and terracotta accent.', prompt: 'Use warm paper tones and one accent.' },
  layout_and_structure: {
    description: 'Hero, features, pricing and footer.',
    prompts: [
      { part: 'Hero', prompt: 'Split hero with a large serif headline.' },
      { part: 'Pricing', prompt: 'Three tiers with one highlighted plan.' },
    ],
  },
  special_ui_components: [
    { component: 'Prompt chip', description: 'Floating prompt card', prompt: 'Show the prompt next to the mockup.' },
  ],
  special_notes: 'Keep the palette warm and restrained.',
});

const foundry: TemplateInfo = {
  id: 1,
  slug: 'saas-landing',
  name: 'Foundry — Editorial SaaS landing',
  description: 'Warm editorial landing page with serif type.',
  category: 'landing',
  tags: ['landing', 'editorial'],
  preset: null,
  prompt: designPrompt,
};

const softly: TemplateInfo = {
  id: 2,
  slug: 'softly-waitlist',
  name: 'Softly — Digital wellness waitlist',
  description: 'Pastel waitlist for a gentle wellness app.',
  category: 'waitlist',
  tags: ['waitlist', 'wellness'],
  preset: null,
  prompt: 'Design a soft pastel wellness waitlist page with a floating pill nav.',
};

const project = {
  id: 7,
  name: 'P',
  prompt: 'Landing',
  current_code: '<html>home</html>',
  session_id: 'sess-1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

beforeEach(() => {
  vi.clearAllMocks();
  useAppStore.setState({
    templatesOpen: true,
    currentProject: null,
    sessionId: 'sess-1',
    currentCode: '',
  });
});

describe('Prompt library gallery', () => {
  it('shows prompt snippets on cards and filters by search and category', async () => {
    vi.mocked(getTemplates).mockResolvedValue([foundry, softly]);
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    expect(await screen.findByText(foundry.name)).toBeInTheDocument();
    expect(screen.getByText(softly.name)).toBeInTheDocument();
    expect(screen.getAllByText(/Warm editorial landing/).length).toBeGreaterThan(0);

    const search = screen.getByLabelText('Поиск по библиотеке промптов');
    await user.type(search, 'wellness');
    expect(screen.getByText(softly.name)).toBeInTheDocument();
    expect(screen.queryByText(foundry.name)).not.toBeInTheDocument();

    await user.click(screen.getByRole('button', { name: 'Очистить поиск' }));
    await user.click(screen.getByRole('button', { name: 'Листы ожидания' }));
    expect(screen.getByText(softly.name)).toBeInTheDocument();
    expect(screen.queryByText(foundry.name)).not.toBeInTheDocument();
  });

  it('copies the readable formatted prompt from a card', async () => {
    vi.mocked(getTemplates).mockResolvedValue([foundry]);
    const user = userEvent.setup();
    const writeText = vi.spyOn(navigator.clipboard, 'writeText').mockResolvedValue(undefined);
    render(<TemplatesGallery />);

    await screen.findByText(foundry.name);
    await user.click(screen.getByRole('button', { name: 'Копировать промпт' }));

    await waitFor(() => expect(writeText).toHaveBeenCalled());
    const copied = writeText.mock.calls[0][0];
    expect(copied).toContain('SUMMARY');
    expect(copied).toContain('Warm editorial landing with a serif display headline.');
    expect(copied).toContain('Hero');
    expect(copied).toContain('Split hero with a large serif headline.');
    expect(copied).toContain('Prompt chip — Floating prompt card');
    expect(toast.success).toHaveBeenCalledWith('Промпт скопирован');
  });

  it('opens a split modal with live preview and parsed prompt sections', async () => {
    vi.mocked(getTemplates).mockResolvedValue([foundry]);
    vi.mocked(getTemplate).mockResolvedValue({
      ...foundry,
      html: '<!DOCTYPE html><html><body><h1>Foundry preview</h1></body></html>',
    });
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    await screen.findByText(foundry.name);
    await user.click(screen.getByRole('button', { name: 'Предпросмотр' }));

    const iframe = await screen.findByTestId('template-preview-iframe');
    expect(iframe.getAttribute('srcdoc')).toContain('Foundry preview');
    expect(screen.getByRole('dialog', { name: foundry.name })).toBeInTheDocument();
    expect(screen.getByTestId('prompt-section-summary')).toHaveTextContent('Warm editorial landing');
    expect(screen.getByTestId('prompt-section-style')).toHaveTextContent('Cream paper, ink text');
    expect(screen.getByTestId('prompt-section-layout')).toHaveTextContent('Split hero with a large serif headline.');
    expect(screen.getByTestId('prompt-section-components')).toHaveTextContent('Show the prompt next to the mockup.');
    expect(screen.getByTestId('prompt-section-notes')).toHaveTextContent('Keep the palette warm');
  });

  it('shows plain custom prompts and resets empty search filters', async () => {
    vi.mocked(getTemplates).mockResolvedValue([softly]);
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    await screen.findByText(softly.name);
    await user.type(screen.getByLabelText('Поиск по библиотеке промптов'), 'zzzz-no-match');
    expect(screen.getByText('Ничего не нашлось. Попробуйте другой запрос или категорию.')).toBeInTheDocument();
    await user.click(screen.getByRole('button', { name: 'Сбросить фильтры' }));
    expect(screen.getByText(softly.name)).toBeInTheDocument();

    vi.mocked(getTemplate).mockResolvedValue({ ...softly, html: '<html><body>Softly</body></html>' });
    await user.click(screen.getByRole('button', { name: 'Предпросмотр' }));
    expect(await screen.findByTestId('template-preview-iframe')).toBeInTheDocument();
    const dialog = screen.getByRole('dialog', { name: softly.name });
    expect(within(dialog).getByText('Design a soft pastel wellness waitlist page with a floating pill nav.')).toBeInTheDocument();
  });

  it('creates a project from the modal use button', async () => {
    vi.mocked(getTemplates).mockResolvedValue([softly]);
    vi.mocked(getTemplate).mockResolvedValue({ ...softly, html: '<html><body>Softly</body></html>' });
    vi.mocked(useTemplate).mockResolvedValue(project as never);
    const user = userEvent.setup();
    render(<TemplatesGallery />);

    await screen.findByText(softly.name);
    await user.click(screen.getByRole('button', { name: 'Предпросмотр' }));
    await screen.findByTestId('template-preview-iframe');
    const dialog = screen.getByRole('dialog', { name: softly.name });
    await user.click(within(dialog).getByRole('button', { name: 'Использовать' }));

    await waitFor(() => expect(useTemplate).toHaveBeenCalledWith('softly-waitlist', 'sess-1'));
    expect(useAppStore.getState().templatesOpen).toBe(false);
  });
});
