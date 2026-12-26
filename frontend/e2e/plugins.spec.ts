import { test, expect, type APIRequestContext } from '@playwright/test';

async function disableAllPlugins(request: APIRequestContext) {
  const response = await request.get('/api/plugins');
  if (!response.ok()) return;
  const data = (await response.json()) as {
    plugins?: Array<{ slug: string; enabled: boolean }>;
    catalog?: Array<{ slug: string; enabled: boolean }>;
  };
  for (const item of [...(data.plugins ?? []), ...(data.catalog ?? [])]) {
    if (item.enabled) {
      await request.post(`/api/plugins/${encodeURIComponent(item.slug)}/disable`);
    }
  }
}

test.afterEach(async ({ request }) => {
  await disableAllPlugins(request);
});

test('plugins dialog: switch theme, connect a plugin and apply it to the project', async ({
  page,
}) => {
  await page.goto('/');
  await page.getByTestId('prompt-input').fill('Создай лендинг для HR-SaaS');
  await page.getByTestId('generate-button').click();

  const previewFrame = page.frameLocator('[data-testid="preview-iframe"]');
  await expect(previewFrame.locator('body')).not.toBeEmpty({ timeout: 30_000 });
  await expect(page.getByRole('button', { name: 'Отменить генерацию' })).toHaveCount(0, {
    timeout: 30_000,
  });

  await page.getByRole('button', { name: 'Плагины' }).click();
  const dialog = page.getByRole('dialog', { name: 'Плагины и темы' });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByText('Встроенные плагины', { exact: true })).toBeVisible();
  await dialog.getByText('Плагины запуска').click();
  await expect(dialog.getByText('SEO и соцсети')).toBeVisible();

  await dialog.getByRole('button', { name: 'Daylight' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'daylight');
  await dialog.getByRole('button', { name: 'Darkroom' }).click();
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'darkroom');

  const seoCard = dialog.getByRole('listitem').filter({ hasText: 'SEO и соцсети' });
  await seoCard.getByRole('button', { name: 'Подключить' }).click();
  await expect(seoCard.getByRole('button', { name: 'Отключить' })).toBeVisible();

  await dialog.getByRole('button', { name: 'Применить к проекту' }).click();
  await expect(page.getByText('Плагины применены: 1')).toBeVisible();
  await expect(previewFrame.locator('meta[property="og:title"]')).toHaveCount(1);
});
