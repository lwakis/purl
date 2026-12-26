import { test, expect } from '@playwright/test';

// E2E coverage for the design-platform surfaces: variants, review comments and
// the asset library. Runs against the mock backend (no external LLM calls).

test('variants dialog generates directions and applies one', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для обжарщика кофе');
  await page.getByRole('button', { name: 'Варианты' }).click();
  const dialog = page.getByRole('dialog', { name: 'Варианты дизайна' });
  await expect(dialog).toBeVisible();
  await dialog.getByRole('button', { name: 'Сгенерировать варианты' }).click();
  await expect(dialog.getByText('Направление 1')).toBeVisible({ timeout: 30_000 });
  await expect(dialog.getByText('Направление 2')).toBeVisible();
  await dialog.getByRole('button', { name: 'Взять это направление' }).first().click();
  await expect(page.getByTestId('preview-iframe')).toBeVisible();
  const frame = page.frameLocator('[data-testid="preview-iframe"]');
  await expect(frame.locator('body')).not.toBeEmpty();
});

test('review mode pins a comment on the preview', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для HR-SaaS');
  const projectCreated = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/projects') && response.request().method() === 'POST',
    { timeout: 30_000 },
  );
  await page.getByTestId('generate-button').click();
  await projectCreated;
  await expect(page.getByTestId('preview-iframe')).toBeVisible();

  await page.getByRole('button', { name: 'Режим ревью' }).click();
  const overlay = page.getByTestId('review-overlay');
  await expect(overlay).toBeVisible();
  await overlay.click({ position: { x: 120, y: 120 } });
  await page.getByPlaceholder('Что здесь изменить?').fill('Сделать заголовок короче');
  await page.getByLabel('Важность').selectOption('high');
  await page.getByLabel('Категория').selectOption('accessibility');
  await page.getByRole('button', { name: 'Добавить комментарий' }).click();
  const pin = page.getByRole('button', { name: /Комментарий в/ });
  await expect(pin).toBeVisible();
  await expect(pin).toHaveAttribute('title', /Высокая/);
});

test('asset library uploads an image', async ({ page }) => {
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для HR-SaaS');
  const projectCreated = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/projects') && response.request().method() === 'POST',
    { timeout: 30_000 },
  );
  await page.getByTestId('generate-button').click();
  await projectCreated;
  await expect(page.getByTestId('preview-iframe')).toBeVisible();

  await page.getByRole('button', { name: 'Ассеты' }).click();
  const dialog = page.getByRole('dialog', { name: 'Библиотека ассетов' });
  await expect(dialog).toBeVisible();
  const png = Buffer.from(
    'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/p9sAAAAASUVORK5CYII=',
    'base64',
  );
  await dialog.locator('input[type="file"]').setInputFiles({
    name: 'hero.png',
    mimeType: 'image/png',
    buffer: png,
  });
  await expect(dialog.getByText('hero.png')).toBeVisible({ timeout: 15_000 });
});

test('exports a multi-page PDF deck', async ({ page }) => {
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (route) => route.abort());
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для HR-SaaS');
  const projectCreated = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/projects') && response.request().method() === 'POST',
    { timeout: 30_000 },
  );
  await page.getByTestId('generate-button').click();
  await projectCreated;
  await expect(page.getByTestId('preview-iframe')).toBeVisible();

  const downloadPromise = page.waitForEvent('download');
  await page.getByRole('button', { name: /Deck/ }).click();
  const download = await downloadPromise;
  expect(download.suggestedFilename()).toBe('presentation-deck.pdf');
});

test('presentation mode steps through sections', async ({ page }) => {
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (route) => route.abort());
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для HR-SaaS');
  const projectCreated = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/projects') && response.request().method() === 'POST',
    { timeout: 30_000 },
  );
  await page.getByTestId('generate-button').click();
  await projectCreated;
  await expect(page.getByTestId('preview-iframe')).toBeVisible();

  await page.getByRole('button', { name: 'Режим презентации' }).click();
  const dialog = page.getByTestId('presentation-mode');
  await expect(dialog).toBeVisible();
  await expect(dialog.getByText(/^1 \/ \d+$/)).toBeVisible();
  await page.keyboard.press('ArrowRight');
  await expect(dialog.getByText(/^2 \/ \d+$/)).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();
});

test('accessibility overlay highlights issues in the preview', async ({ page }) => {
  await page.route(/fonts\.(googleapis|gstatic)\.com/, (route) => route.abort());
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Лендинг для HR-SaaS');
  const projectCreated = page.waitForResponse(
    (response) =>
      response.url().endsWith('/api/projects') && response.request().method() === 'POST',
    { timeout: 30_000 },
  );
  await page.getByTestId('generate-button').click();
  await projectCreated;
  await expect(page.getByTestId('preview-iframe')).toBeVisible();
  const frame = page.frameLocator('[data-testid="preview-iframe"]');
  await expect(frame.locator('body')).not.toBeEmpty();

  await page.getByRole('button', { name: /A11y/ }).click();
  await expect(frame.locator('#purl-a11y-badge')).toBeVisible();
  await expect(frame.locator('#purl-a11y-badge')).toContainText('A11y');
});
