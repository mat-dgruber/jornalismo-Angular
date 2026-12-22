import { test, expect, Page } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

async function mockPublicApis(page: Page) {
  await page.route('**/api/blog/**', (route) =>
    route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify([
        {
          id: 1,
          title: 'Ensaio Editorial',
          subtitle: 'Comunicação e sociedade',
          slug: 'ensaio-editorial',
          content: '<p>Conteúdo de teste.</p>',
          category: 'Jornalismo',
          published_date: '2026-12-01T10:00:00Z',
          author: 'maria',
        },
      ]),
    })
  );
  await page.route('**/api/artigos/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  );
  await page.route('**/api/projetos/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  );
  await page.route('**/api/materiais/**', (route) =>
    route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  );
}

test.describe('Portal público e proteção de rotas', () => {
  test.beforeEach(async ({ page }) => {
    await mockPublicApis(page);
  });

  test('carrega home com exatamente um landmark <main>', async ({ page }) => {
    await page.goto('/');
    await expect(page.locator('main')).toHaveCount(1);
    await expect(page).toHaveTitle(/Maria Izabela/i);

    const a11yResults = await new AxeBuilder({ page })
      .withTags(['wcag2a', 'wcag2aa', 'wcag22aa'])
      .analyze();
    const blocking = a11yResults.violations.filter(
      (v) => v.impact === 'critical' || v.impact === 'serious'
    );
    expect(blocking).toEqual([]);
  });

  for (const route of ['/artigos', '/projetos', '/materiais', '/contato']) {
    test(`rota ${route} mantém landmark <main> único`, async ({ page }) => {
      await page.goto(route);
      await expect(page.locator('main')).toHaveCount(1);
    });
  }

  test('rota /admin redireciona visitante anônimo para /login', async ({ page }) => {
    await page.goto('/admin');
    await expect(page).toHaveURL(/\/login/);
    await expect(page.locator('main')).toHaveCount(1);
  });
});
