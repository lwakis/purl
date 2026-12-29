import { describe, it, expect, vi, beforeEach } from 'vitest';
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import PresetPicker from './PresetPicker';
import { useAppStore } from '../store/appStore';
import type { PresetInfo } from '../types';

vi.mock('../services/api', () => ({
  getPresets: vi.fn(),
  createCustomPreset: vi.fn(),
  deleteCustomPreset: vi.fn(),
}));

vi.mock('react-hot-toast', () => {
  const toast = Object.assign(vi.fn(), { success: vi.fn(), error: vi.fn() });
  return { default: toast };
});

import toast from 'react-hot-toast';
import { createCustomPreset, deleteCustomPreset, getPresets } from '../services/api';

const presets: PresetInfo[] = [
  {
    id: 'swiss',
    name: { ru: 'Швейцарский', en: 'Swiss' },
    description: { ru: 'Точная сетка и ясная типографика', en: 'Precise grid and clear type' },
    swatch: ['#111111', '#F4F0E8', '#E04A2F'],
  },
  {
    id: 'brutalist',
    name: { ru: 'Брутализм', en: 'Brutalist' },
    description: { ru: 'Крупные блоки и резкий контраст', en: 'Heavy blocks and sharp contrast' },
    swatch: ['#EDEAE2', '#1C1A17', '#D8492F'],
  },
];

beforeEach(() => {
  vi.clearAllMocks();
  useAppStore.setState({ preset: null, isGenerating: false });
});

describe('PresetPicker', () => {
  it('renders only the Auto chip while the catalogue is loading', () => {
    vi.mocked(getPresets).mockReturnValue(new Promise(() => {}));

    render(<PresetPicker />);

    expect(screen.getByRole('radiogroup', { name: 'Выбор стиля' })).toHaveAttribute(
      'aria-busy',
      'true',
    );
    expect(screen.getByRole('radio', { name: 'Авто' })).toBeChecked();
    expect(screen.queryByRole('radio', { name: 'Швейцарский' })).not.toBeInTheDocument();
  });

  it('degrades to the Auto chip when loading the catalogue fails', async () => {
    vi.mocked(getPresets).mockRejectedValue(new Error('offline'));

    render(<PresetPicker />);

    await waitFor(() => expect(getPresets).toHaveBeenCalledTimes(1));
    expect(screen.getByRole('radio', { name: 'Авто' })).toBeChecked();
    expect(screen.getAllByRole('radio')).toHaveLength(1);
    expect(screen.queryByRole('radio', { name: 'Брутализм' })).not.toBeInTheDocument();
  });

  it('renders Auto plus every preset in API order', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);

    render(<PresetPicker />);

    await screen.findByRole('radio', { name: 'Швейцарский' });
    const radios = screen.getAllByRole('radio');
    expect(radios.map((radio) => radio.getAttribute('aria-label'))).toEqual([
      'Авто',
      'Швейцарский',
      'Брутализм',
    ]);
    expect(screen.getByRole('radio', { name: 'Авто' })).toBeChecked();
    expect(screen.getByTestId('preset-description')).toHaveTextContent(
      'Стиль подбирается по промпту',
    );
  });

  it('selects a preset, updates the store and shows its description', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    const user = userEvent.setup();

    render(<PresetPicker />);
    await user.click(await screen.findByRole('radio', { name: 'Брутализм' }));

    expect(useAppStore.getState().preset).toBe('brutalist');
    expect(screen.getByRole('radio', { name: 'Брутализм' })).toBeChecked();
    expect(screen.getByRole('radio', { name: 'Авто' })).not.toBeChecked();
    expect(screen.getByTestId('preset-description')).toHaveTextContent(
      'Крупные блоки и резкий контраст',
    );

    await user.click(screen.getByRole('radio', { name: 'Авто' }));
    expect(useAppStore.getState().preset).toBeNull();
    expect(screen.getByRole('radio', { name: 'Авто' })).toBeChecked();
  });

  it('reflects the preset already stored on the project', async () => {
    useAppStore.setState({ preset: 'swiss' });
    vi.mocked(getPresets).mockResolvedValue(presets);

    render(<PresetPicker />);

    expect(await screen.findByRole('radio', { name: 'Швейцарский' })).toBeChecked();
    expect(screen.getByRole('radio', { name: 'Авто' })).not.toBeChecked();
  });

  it('moves the selection with the arrow keys', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    const user = userEvent.setup();

    render(<PresetPicker />);
    const auto = await screen.findByRole('radio', { name: 'Авто' });
    auto.focus();
    await user.keyboard('{ArrowRight}');

    expect(useAppStore.getState().preset).toBe('swiss');
    expect(screen.getByRole('radio', { name: 'Швейцарский' })).toHaveFocus();
    expect(screen.getByRole('radio', { name: 'Швейцарский' })).toBeChecked();
  });

  it('disables every chip while generating', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    useAppStore.setState({ isGenerating: true });

    render(<PresetPicker />);

    await screen.findByRole('radio', { name: 'Швейцарский' });
    for (const radio of screen.getAllByRole('radio')) {
      expect(radio).toBeDisabled();
    }
  });

  it('compact variant opens a listbox and selects a preset', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    const user = userEvent.setup();

    render(<PresetPicker compact />);

    const trigger = screen.getByRole('button', { name: 'Стиль: Авто' });
    expect(trigger).toHaveTextContent('Авто');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();

    await user.click(trigger);
    const listbox = screen.getByRole('listbox', { name: 'Выбор стиля' });
    expect(listbox).toBeInTheDocument();
    expect(screen.getByText('Стиль подбирается по промпту')).toBeInTheDocument();

    await user.click(screen.getByRole('option', { name: 'Брутализм' }));

    expect(useAppStore.getState().preset).toBe('brutalist');
    expect(trigger).toHaveTextContent('Брутализм');
    expect(trigger).toHaveAccessibleName('Стиль: Брутализм');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
  });

  it('creates a custom preset and reloads the catalogue', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    vi.mocked(createCustomPreset).mockResolvedValue({
      id: 'custom-warm',
      name: 'Warm',
      description: 'Cozy',
      swatch: ['#abcdef', '#F7F5F0', '#F06A52'],
      fragment: 'warm colors',
      custom: true,
    });
    const user = userEvent.setup();
    render(<PresetPicker />);
    await screen.findByRole('radio', { name: 'Швейцарский' });

    await user.click(screen.getByRole('button', { name: 'Свой стиль' }));
    expect(screen.getByRole('dialog', { name: 'Создать свой стиль' })).toBeInTheDocument();
    await user.type(screen.getByPlaceholderText('Например, «Тёплый минимализм»'), '  Warm  ');
    await user.type(screen.getByPlaceholderText('Коротко о характере стиля'), '  Cozy  ');
    await user.type(
      screen.getByPlaceholderText('Опишите стиль: цвета, типографика, настроение…'),
      '  warm colors  ',
    );
    fireEvent.change(screen.getByLabelText('Цвета 1'), { target: { value: '#abcdef' } });
    await user.click(screen.getByRole('button', { name: 'Сохранить стиль' }));

    await waitFor(() =>
      expect(createCustomPreset).toHaveBeenCalledWith({
        name: 'Warm',
        description: 'Cozy',
        swatch: ['#abcdef', '#F7F5F0', '#F06A52'],
        fragment: 'warm colors',
      }),
    );
    expect(useAppStore.getState().preset).toBe('custom-warm');
    expect(toast.success).toHaveBeenCalledWith('Стиль создан');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    await waitFor(() => expect(getPresets).toHaveBeenCalledTimes(2));
  });

  it('reloads the catalogue when another panel saves a preset', async () => {
    const added: PresetInfo = {
      id: 'custom-brand',
      name: { ru: 'Бренд', en: 'Brand' },
      description: { ru: '', en: '' },
      swatch: ['#111111', '#222222', '#333333'],
    };
    vi.mocked(getPresets).mockResolvedValueOnce(presets).mockResolvedValueOnce([...presets, added]);
    render(<PresetPicker />);
    await screen.findByRole('radio', { name: 'Швейцарский' });

    await act(async () => {
      window.dispatchEvent(new Event('purl:presets-changed'));
    });

    expect(await screen.findByRole('radio', { name: 'Бренд' })).toBeInTheDocument();
    expect(getPresets).toHaveBeenCalledTimes(2);
  });

  it('deletes a custom preset and clears the selection', async () => {
    const custom: PresetInfo = {
      id: 'custom-warm',
      name: { ru: 'Тёплый', en: 'Warm' },
      description: { ru: '', en: '' },
      swatch: ['#111111', '#222222', '#333333'],
    };
    vi.mocked(getPresets).mockResolvedValue([...presets, custom]);
    vi.mocked(deleteCustomPreset).mockResolvedValue(undefined);
    vi.spyOn(window, 'confirm').mockReturnValue(true);
    useAppStore.setState({ preset: 'custom-warm' });
    const user = userEvent.setup();
    render(<PresetPicker />);
    await screen.findByRole('radio', { name: 'Тёплый' });

    await user.click(screen.getByRole('button', { name: 'Свой стиль' }));
    await user.click(screen.getByRole('button', { name: 'Удалить стиль: Тёплый' }));

    await waitFor(() => expect(deleteCustomPreset).toHaveBeenCalledWith('custom-warm'));
    expect(useAppStore.getState().preset).toBeNull();
    expect(toast.success).toHaveBeenCalledWith('Стиль удалён');
  });

  it('reports custom preset creation and deletion failures', async () => {
    const custom: PresetInfo = {
      id: 'custom-warm',
      name: { ru: 'Тёплый', en: 'Warm' },
      description: { ru: '', en: '' },
      swatch: ['#111111', '#222222', '#333333'],
    };
    vi.mocked(getPresets).mockResolvedValue([custom]);
    vi.mocked(createCustomPreset).mockRejectedValue(new Error('create failed'));
    vi.mocked(deleteCustomPreset).mockRejectedValue(new Error('delete failed'));
    vi.spyOn(window, 'confirm').mockReturnValue(true);
    const user = userEvent.setup();
    render(<PresetPicker />);
    await screen.findByRole('radio', { name: 'Тёплый' });

    await user.click(screen.getByRole('button', { name: 'Свой стиль' }));
    await user.type(screen.getByPlaceholderText('Например, «Тёплый минимализм»'), 'Warm');
    await user.type(
      screen.getByPlaceholderText('Опишите стиль: цвета, типографика, настроение…'),
      'warm',
    );
    await user.click(screen.getByRole('button', { name: 'Сохранить стиль' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('create failed'));

    await user.click(screen.getByRole('button', { name: 'Удалить стиль: Тёплый' }));
    await waitFor(() => expect(toast.error).toHaveBeenCalledWith('delete failed'));
  });

  it('closes the compact popover on outside click and Escape', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    const user = userEvent.setup();
    render(<PresetPicker compact />);
    const trigger = screen.getByRole('button', { name: 'Стиль: Авто' });

    await user.click(trigger);
    expect(screen.getByRole('listbox')).toBeInTheDocument();
    await user.click(document.body);
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();

    await user.click(trigger);
    await user.keyboard('{Escape}');
    expect(screen.queryByRole('listbox')).not.toBeInTheDocument();
    expect(trigger).toHaveFocus();
  });

  it('supports Home and End in the chip row', async () => {
    vi.mocked(getPresets).mockResolvedValue(presets);
    const user = userEvent.setup();
    render(<PresetPicker />);
    const auto = await screen.findByRole('radio', { name: 'Авто' });
    auto.focus();

    await user.keyboard('{End}');
    expect(useAppStore.getState().preset).toBe('brutalist');
    await user.keyboard('{Home}');
    expect(useAppStore.getState().preset).toBeNull();
  });
});
