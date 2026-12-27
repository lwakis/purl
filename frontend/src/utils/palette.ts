import { DEFAULT_DESIGN_COLORS } from './designTokens';

export function parseHex(value: string): [number, number, number] | null {
  const hex = value.trim().replace('#', '');
  if (!/^[0-9a-f]{3}$|^[0-9a-f]{6}$/i.test(hex)) return null;
  const full =
    hex.length === 3
      ? hex
          .split('')
          .map((ch) => ch + ch)
          .join('')
      : hex;
  return [
    parseInt(full.slice(0, 2), 16),
    parseInt(full.slice(2, 4), 16),
    parseInt(full.slice(4, 6), 16),
  ];
}

export function luminance(rgb: [number, number, number]): number {
  const channels = rgb.map((value) => {
    const channel = value / 255;
    return channel <= 0.03928 ? channel / 12.92 : ((channel + 0.055) / 1.055) ** 2.4;
  });
  return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2];
}

export function contrastRatio(foreground: string, background: string): number | null {
  const fg = parseHex(foreground);
  const bg = parseHex(background);
  if (!fg || !bg) return null;
  const l1 = luminance(fg);
  const l2 = luminance(bg);
  return (Math.max(l1, l2) + 0.05) / (Math.min(l1, l2) + 0.05);
}

export function rgbToHex(rgb: [number, number, number]): string {
  return `#${rgb
    .map((value) => value.toString(16).padStart(2, '0'))
    .join('')
    .toUpperCase()}`;
}

export function mixHex(a: string, b: string, ratio: number): string {
  const first = parseHex(a);
  const second = parseHex(b);
  if (!first || !second) return a;
  return rgbToHex([
    Math.round(first[0] * (1 - ratio) + second[0] * ratio),
    Math.round(first[1] * (1 - ratio) + second[1] * ratio),
    Math.round(first[2] * (1 - ratio) + second[2] * ratio),
  ]);
}

export function saturation(rgb: [number, number, number]): number {
  const max = Math.max(...rgb) / 255;
  const min = Math.min(...rgb) / 255;
  if (max === min) return 0;
  const lightness = (max + min) / 2;
  return lightness > 0.5 ? (max - min) / (2 - max - min) : (max - min) / (max + min);
}

export function extractPaletteFromDataUrl(dataUrl: string): Promise<string[]> {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.onload = () => {
      try {
        const canvas = document.createElement('canvas');
        const size = 48;
        canvas.width = size;
        canvas.height = size;
        const context = canvas.getContext('2d');
        if (!context) {
          reject(new Error('Canvas unavailable'));
          return;
        }
        context.drawImage(image, 0, 0, size, size);
        const data = context.getImageData(0, 0, size, size).data;
        const buckets = new Map<string, { count: number; r: number; g: number; b: number }>();
        for (let index = 0; index < data.length; index += 4) {
          if (data[index + 3] < 128) continue;
          const r = data[index];
          const g = data[index + 1];
          const b = data[index + 2];
          const key = `${r >> 4}-${g >> 4}-${b >> 4}`;
          const entry = buckets.get(key) || { count: 0, r: 0, g: 0, b: 0 };
          entry.count += 1;
          entry.r += r;
          entry.g += g;
          entry.b += b;
          buckets.set(key, entry);
        }
        const colors = Array.from(buckets.values())
          .sort((a, b) => b.count - a.count)
          .slice(0, 12)
          .map(
            (entry) =>
              [
                Math.round(entry.r / entry.count),
                Math.round(entry.g / entry.count),
                Math.round(entry.b / entry.count),
              ] as [number, number, number],
          );
        if (!colors.length) {
          reject(new Error('No colors found'));
          return;
        }
        resolve(colors.map(rgbToHex));
      } catch (err) {
        reject(err);
      }
    };
    image.onerror = () => reject(new Error('Image failed to load'));
    image.src = dataUrl;
  });
}

export function derivePaletteTokens(
  palette: string[],
  currentColors: Record<string, string>,
): Record<string, string> {
  const analyzed = palette
    .map((hex) => {
      const rgb = parseHex(hex);
      return rgb ? { hex, lum: luminance(rgb), sat: saturation(rgb) } : null;
    })
    .filter((item): item is { hex: string; lum: number; sat: number } => item !== null);
  if (!analyzed.length) return currentColors;
  const sorted = [...analyzed].sort((a, b) => a.lum - b.lum);
  const darkest = sorted[0].hex;
  const lightest = sorted[sorted.length - 1].hex;
  const bySaturation = [...analyzed].sort((a, b) => b.sat - a.sat);
  const primary = bySaturation[0]?.hex || currentColors.primary;
  const accent = bySaturation.find((item) => item.hex !== primary)?.hex || primary;
  let background = lightest;
  let text = darkest;
  if ((contrastRatio(text, background) ?? 0) < 4.5) {
    background = DEFAULT_DESIGN_COLORS.background;
    text = DEFAULT_DESIGN_COLORS.text;
  }
  return {
    ...currentColors,
    background,
    surface: mixHex(background, DEFAULT_DESIGN_COLORS.surface, 0.6),
    text,
    muted: mixHex(text, background, 0.55),
    primary,
    accent,
    border: mixHex(background, text, 0.14),
  };
}
