import { afterEach, describe, expect, it, vi } from 'vitest';
import {
  contrastRatio,
  derivePaletteTokens,
  extractPaletteFromDataUrl,
  luminance,
  mixHex,
  parseHex,
  rgbToHex,
  saturation,
} from './palette';
import { DEFAULT_DESIGN_COLORS } from './designTokens';

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe('palette color helpers', () => {
  it('parses short and long hex values and rejects invalid input', () => {
    expect(parseHex('#fff')).toEqual([255, 255, 255]);
    expect(parseHex('  #112233 ')).toEqual([17, 34, 51]);
    expect(parseHex('nope')).toBeNull();
  });

  it('converts, mixes and measures colors', () => {
    expect(rgbToHex([255, 0, 128])).toBe('#FF0080');
    expect(mixHex('#000000', '#FFFFFF', 0.5)).toBe('#808080');
    expect(mixHex('not-a-color', '#FFFFFF', 0.5)).toBe('not-a-color');
    expect(luminance([255, 255, 255])).toBeCloseTo(1, 5);
    expect(luminance([0, 0, 0])).toBeCloseTo(0, 5);
    expect(contrastRatio('#000000', '#FFFFFF')).toBeCloseTo(21, 1);
    expect(contrastRatio('not-a-color', '#FFFFFF')).toBeNull();
    expect(saturation([255, 0, 0])).toBe(1);
    expect(saturation([128, 128, 128])).toBe(0);
  });
});

describe('derivePaletteTokens', () => {
  const current = { ...DEFAULT_DESIGN_COLORS };

  it('keeps current colors when the palette has no valid hex values', () => {
    expect(derivePaletteTokens(['not-a-color'], current)).toBe(current);
  });

  it('picks dark, light and saturated colors from a palette', () => {
    const result = derivePaletteTokens(['#101010', '#F5F5F5', '#E63946', '#457B9D'], current);

    expect(result.background).toBe('#F5F5F5');
    expect(result.text).toBe('#101010');
    expect(result.primary).toBe('#E63946');
    expect(result.accent).toBe('#457B9D');
    expect(result.surface).toBe(mixHex('#F5F5F5', '#FFFFFF', 0.6));
    expect(result.border).toBe(mixHex('#F5F5F5', '#101010', 0.14));
  });

  it('falls back to default background and text when contrast is too low', () => {
    const result = derivePaletteTokens(['#777777', '#888888'], current);

    expect(result.background).toBe(DEFAULT_DESIGN_COLORS.background);
    expect(result.text).toBe(DEFAULT_DESIGN_COLORS.text);
  });
});

describe('extractPaletteFromDataUrl', () => {
  class FakeImage {
    onload: (() => void) | null = null;
    onerror: (() => void) | null = null;
    naturalWidth = 1;
    naturalHeight = 1;
    set src(_value: string) {
      queueMicrotask(() => this.onload?.());
    }
  }

  it('extracts dominant colors from image pixels', async () => {
    vi.stubGlobal('Image', FakeImage);
    const pixels = new Uint8ClampedArray([
      255, 0, 0, 255,
      255, 0, 0, 255,
      0, 0, 255, 255,
      0, 0, 0, 0,
    ]);
    const context = {
      drawImage: vi.fn(),
      getImageData: vi.fn(() => ({ data: pixels })),
    };
    vi.spyOn(document, 'createElement').mockReturnValue({
      width: 0,
      height: 0,
      getContext: () => context,
    } as unknown as HTMLCanvasElement);

    const colors = await extractPaletteFromDataUrl('data:image/png;base64,abc');

    expect(colors).toHaveLength(2);
    expect(colors).toContain('#FF0000');
    expect(colors).toContain('#0000FF');
  });

  it('rejects when the canvas is unavailable', async () => {
    vi.stubGlobal('Image', FakeImage);
    vi.spyOn(document, 'createElement').mockReturnValue({
      width: 0,
      height: 0,
      getContext: () => null,
    } as unknown as HTMLCanvasElement);

    await expect(extractPaletteFromDataUrl('data:image/png;base64,abc')).rejects.toThrow(
      'Canvas unavailable',
    );
  });

  it('rejects when no opaque colors are found', async () => {
    vi.stubGlobal('Image', FakeImage);
    const context = {
      drawImage: vi.fn(),
      getImageData: vi.fn(() => ({ data: new Uint8ClampedArray([0, 0, 0, 0]) })),
    };
    vi.spyOn(document, 'createElement').mockReturnValue({
      width: 0,
      height: 0,
      getContext: () => context,
    } as unknown as HTMLCanvasElement);

    await expect(extractPaletteFromDataUrl('data:image/png;base64,abc')).rejects.toThrow(
      'No colors found',
    );
  });

  it('rejects when the image fails to load', async () => {
    class FailingImage {
      onload: (() => void) | null = null;
      onerror: (() => void) | null = null;
      set src(_value: string) {
        queueMicrotask(() => this.onerror?.());
      }
    }
    vi.stubGlobal('Image', FailingImage);

    await expect(extractPaletteFromDataUrl('data:image/png;base64,abc')).rejects.toThrow(
      'Image failed to load',
    );
  });
});
