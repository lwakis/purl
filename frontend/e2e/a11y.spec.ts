import { test, expect, type Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

// Automated WCAG 2.1 A/AA checks for the surfaces a user meets first: the
// landing, the generated workspace (preview and code), and the command palette.
// These are regression gates, not a substitute for manual keyboard testing
// (covered in keyboard.spec.ts).

const WCAG_TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa'];

async function expectNoA11yViolations(page: Page, surface: string) {
  const results = await new AxeBuilder({ page })
    // The preview is user-authored (or mock) content, so its own markup and
    // contrast are out of scope for the product UI gate.
    .exclude('[data-testid="preview-iframe"]')
    .withTags(WCAG_TAGS)
    .analyze();

  const summary = results.violations.map((violation) => ({
    id: violation.id,
    impact: violation.impact,
    help: violation.help,
    nodes: violation.nodes.map((node) => node.target.join(' ')),
  }));

  expect(summary, `${surface} has accessibility violations`).toEqual([]);
}

async function generateMockPage(page: Page) {
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Создай лендинг для HR-SaaS');
  await page.getByTestId('generate-button').click();
  const previewFrame = page.frameLocator('[data-testid="preview-iframe"]');
  await expect(previewFrame.locator('body')).not.toBeEmpty({ timeout: 30_000 });
  await expect(page.getByRole('button', { name: 'Отменить генерацию' })).toHaveCount(0, {
    timeout: 30_000,
  });
}

test('landing has no detectable WCAG A/AA violations', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByTestId('prompt-input')).toBeVisible();

  await expectNoA11yViolations(page, 'landing');
});

test('workspace preview has no detectable WCAG A/AA violations', async ({ page }) => {
  await generateMockPage(page);

  await expectNoA11yViolations(page, 'workspace preview');
});

test('code view has no detectable WCAG A/AA violations', async ({ page }) => {
  await generateMockPage(page);
  await page.getByRole('button', { name: 'Код' }).click();
  await expect(page.getByRole('button', { name: 'Найти в коде' })).toBeVisible();

  await expectNoA11yViolations(page, 'code view');
});

test('command palette has no detectable WCAG A/AA violations', async ({ page }) => {
  await page.goto('/');
  // Wait for the instance check to finish and the app shell to mount.
  const prompt = page.getByTestId('prompt-input');
  await expect(prompt).toBeVisible();
  await prompt.focus();
  await page.keyboard.press('Control+k');
  await expect(page.getByRole('dialog', { name: 'Палитра команд' })).toBeVisible();

  await expectNoA11yViolations(page, 'command palette');
});

test('model picker has no detectable WCAG A/AA violations', async ({ page }) => {
  await generateMockPage(page);
  await page.getByRole('button', { name: /Выбор модели/ }).click();
  await expect(page.getByRole('listbox', { name: 'Выбор модели' })).toBeVisible();

  await expectNoA11yViolations(page, 'model picker');
});

test('preset picker has no detectable WCAG A/AA violations', async ({ page }) => {
  await generateMockPage(page);
  await page.getByRole('button', { name: /^Стиль:/ }).click();
  await expect(page.getByRole('listbox', { name: 'Выбор стиля' })).toBeVisible();

  await expectNoA11yViolations(page, 'preset picker');
});

test('mobile workspace has no detectable WCAG A/AA violations', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await generateMockPage(page);
  await page.getByRole('button', { name: 'Панель дизайнера' }).click();
  await expect(page.getByRole('dialog', { name: 'Панель дизайнера' })).toBeVisible();

  await expectNoA11yViolations(page, 'mobile workspace');
});
