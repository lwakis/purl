import { test, expect, type Page } from '@playwright/test';

// Keyboard and focus-management regressions for the surfaces covered by the
// automated WCAG scan: the command palette, the preset radiogroup and the
// mobile chat dialog. Run against the mock backend (see playwright.config.ts).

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

test('command palette opens from the keyboard and restores focus on Escape', async ({ page }) => {
  await page.goto('/');

  const prompt = page.getByTestId('prompt-input');
  await expect(prompt).toBeVisible();
  await prompt.focus();

  await page.keyboard.press('Control+k');
  const search = page.getByRole('combobox', { name: 'Команда или поиск…' });
  await expect(search).toBeFocused();

  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog', { name: 'Палитра команд' })).toHaveCount(0);
  await expect(prompt).toBeFocused();
});

test('preset chips are one tab stop and respond to arrow keys', async ({ page }) => {
  await page.goto('/');

  const auto = page.getByRole('radio', { name: 'Авто' });
  const swiss = page.getByRole('radio', { name: 'Швейцарский' });
  await expect(auto).toBeVisible();
  await expect(swiss).toBeVisible();

  // Roving tabindex: the selected chip is the row's only tab stop, so Tab
  // leaves the group instead of stepping through every preset.
  await auto.focus();
  await page.keyboard.press('Tab');
  await expect(page.locator('[role="radio"]:focus')).toHaveCount(0);

  await auto.focus();
  await page.keyboard.press('ArrowRight');
  await expect(swiss).toBeChecked();
  await expect(swiss).toBeFocused();

  await page.keyboard.press('ArrowLeft');
  await expect(auto).toBeChecked();
  await expect(auto).toBeFocused();
});

test('mobile chat dialog traps focus and returns it to the trigger', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await generateMockPage(page);

  const trigger = page.getByRole('button', { name: 'Панель дизайнера' });
  await trigger.click();

  const dialog = page.getByRole('dialog', { name: 'Панель дизайнера' });
  await expect(dialog).toBeVisible();
  await expect(dialog).toBeFocused();

  // Shift+Tab from the dialog container wraps to the last control inside it,
  // never to the page behind the modal.
  await page.keyboard.press('Shift+Tab');
  const focusedInsideDialog = await dialog.evaluate((node) =>
    node.contains(document.activeElement),
  );
  expect(focusedInsideDialog).toBe(true);

  await page.keyboard.press('Escape');
  await expect(dialog).toHaveCount(0);
  await expect(trigger).toBeFocused();
});
