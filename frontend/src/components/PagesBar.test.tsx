import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useAppStore } from '../store/appStore';
import type { Project, ProjectPage } from '../types';

vi.mock('../services/api', () => ({
  createPage: vi.fn(),
  deletePage: vi.fn(),
  getPages: vi.fn(),
  reorderPages: vi.fn(),
  updatePage: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import { createPage, deletePage, getPages, reorderPages, updatePage } from '../services/api';
import PagesBar from './PagesBar';

const project: Project = {
  id: 7,
  name: 'P',
  prompt: 'Landing',
  current_code: '<html>home</html>',
  session_id: 'sess-1',
  preset: null,
  created_at: '2024-01-01T00:00:00Z',
  updated_at: '2024-01-01T00:00:00Z',
};

const home: ProjectPage = {
  id: 1,
  project_id: 7,
  slug: 'home',
  title: 'Home',
  html: '<html>home</html>',
  order: 0,
  is_home: true,
};

const about: ProjectPage = {
  id: 2,
  project_id: 7,
  slug: 'about',
  title: 'About',
  html: '<html>about</html>',
  order: 1,
  is_home: false,
};

beforeEach(() => {
  vi.clearAllMocks();
  useAppStore.setState({
    currentProject: project,
    pages: [home, about],
    activePageSlug: 'home',
    currentCode: '<html>home</html>',
  });
});

describe('PagesBar page management', () => {
  it('adds a page from the overview', async () => {
    vi.mocked(createPage).mockResolvedValue({
      id: 3,
      project_id: 7,
      slug: 'pricing',
      title: 'Pricing',
      html: '',
      order: 2,
      is_home: false,
    });
    const user = userEvent.setup();
    render(<PagesBar />);

    await user.click(screen.getByRole('button', { name: 'Все страницы' }));
    await user.type(screen.getByLabelText('Заголовок новой страницы'), 'Pricing');
    await user.type(screen.getByLabelText('Slug новой страницы'), 'pricing');
    await user.click(screen.getByRole('button', { name: 'Добавить страницу' }));

    await waitFor(() =>
      expect(createPage).toHaveBeenCalledWith(
        7,
        expect.objectContaining({ slug: 'pricing', title: 'Pricing', is_home: false }),
      ),
    );
    expect(useAppStore.getState().pages.map((page) => page.slug)).toEqual([
      'home',
      'about',
      'pricing',
    ]);
  });

  it('renames a page and updates its slug', async () => {
    vi.mocked(updatePage).mockResolvedValue({ ...about, title: 'Company', slug: 'company' });
    vi.mocked(getPages).mockResolvedValue([
      home,
      { ...about, title: 'Company', slug: 'company' },
    ]);
    const user = userEvent.setup();
    render(<PagesBar />);

    await user.click(screen.getByRole('button', { name: 'Все страницы' }));
    const titleInput = screen.getByLabelText('Заголовок страницы: About');
    await user.clear(titleInput);
    await user.type(titleInput, 'Company');
    const slugInput = screen.getByLabelText('Slug страницы: About');
    await user.clear(slugInput);
    await user.type(slugInput, 'company');
    await user.click(screen.getAllByRole('button', { name: 'Сохранить страницу' })[1]);

    await waitFor(() =>
      expect(updatePage).toHaveBeenCalledWith(7, 2, { title: 'Company', slug: 'company' }),
    );
    expect(useAppStore.getState().pages[1].slug).toBe('company');
  });

  it('reorders pages and promotes a new home page', async () => {
    vi.mocked(reorderPages).mockResolvedValue([
      { ...about, order: 0 },
      { ...home, order: 1 },
    ]);
    vi.mocked(updatePage).mockResolvedValue({ ...about, is_home: true });
    const user = userEvent.setup();
    render(<PagesBar />);

    await user.click(screen.getByRole('button', { name: 'Все страницы' }));
    await user.click(screen.getAllByRole('button', { name: 'Поднять страницу' })[1]);
    await waitFor(() => expect(reorderPages).toHaveBeenCalledWith(7, ['about', 'home']));

    await user.click(screen.getAllByRole('button', { name: 'Сделать главной' })[0]);
    await waitFor(() =>
      expect(updatePage).toHaveBeenCalledWith(7, 2, { is_home: true }),
    );
    expect(useAppStore.getState().pages.find((page) => page.slug === 'about')?.is_home).toBe(true);
  });

  it('deletes a page after confirmation and refuses to delete the last one', async () => {
    vi.mocked(deletePage).mockResolvedValue(undefined);
    const confirm = vi.spyOn(window, 'confirm').mockReturnValue(true);
    const user = userEvent.setup();
    render(<PagesBar />);

    await user.click(screen.getByRole('button', { name: 'Все страницы' }));
    await user.click(screen.getAllByRole('button', { name: 'Удалить страницу' })[1]);
    await waitFor(() => expect(deletePage).toHaveBeenCalledWith(7, 2));
    expect(useAppStore.getState().pages.map((page) => page.slug)).toEqual(['home']);

    await user.click(screen.getByRole('button', { name: 'Удалить страницу' }));
    expect(deletePage).toHaveBeenCalledTimes(1);
    confirm.mockRestore();
  });
});
