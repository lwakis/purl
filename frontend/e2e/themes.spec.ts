import { test, expect } from '@playwright/test';

// Visual regression for every shell theme. Each test switches the theme through
// the command palette (the real user path), waits for the data-theme attribute
// and captures the landing surface with the rotating prompt placeholder masked.

const THEMES = [
  ['darkroom', 'Darkroom'],
  ['graphite', 'Graphite'],
  ['amber', 'Amber'],
  ['midnight', 'Midnight'],
  ['daylight', 'Daylight'],
  ['contrast', 'Contrast'],
] as const;

for (const [id, label] of THEMES) {
  test(`theme ${id}: visual regression`, async ({ page }) => {
    await page.addInitScript(() => {
      localStorage.setItem('purl-onboarding-dismissed', '1');
    });
    await page.goto('/');
    await expect(page.getByTestId('prompt-input')).toBeVisible();
    await expect(page.getByRole('radio', { name: 'Авто' })).toBeVisible();

    await page.keyboard.press('Control+k');
    const search = page.getByRole('combobox', { name: 'Команда или поиск…' });
    await expect(search).toBeVisible();
    await search.fill(`Тема: ${label}`);
    await page.getByRole('option', { name: `Тема: ${label}` }).click();
    await expect(page.locator('html')).toHaveAttribute('data-theme', id);

    await expect(page).toHaveScreenshot(`theme-${id}.png`, {
      fullPage: true,
      animations: 'disabled',
      mask: [page.getByTestId('prompt-input')],
      maxDiffPixelRatio: 0.02,
    });
  });
}
