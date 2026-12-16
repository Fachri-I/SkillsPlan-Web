import { test, expect } from '@playwright/test';

// Run against a build made with the production data-source setting.
const BASE = process.env.BASE_URL ?? 'http://localhost:3000';
const HEALTH_PATH = process.env.HEALTH_PATH ?? '/api/health'; // adapt to the project
const USER = process.env.TEST_USER_EMAIL ?? '';
const PASS = process.env.TEST_USER_PASSWORD ?? '';

test('server identity: health endpoint answers on the expected port', async ({ request }) => {
  const r = await request.get(`${BASE}${HEALTH_PATH}`);
  expect(r.ok()).toBeTruthy();
});

test('plain GET without an Origin header is served', async ({ request }) => {
  const r = await request.get(`${BASE}/`, { headers: {} });
  expect(r.status()).toBeLessThan(400);
});

test('root route is not a placeholder', async ({ page }) => {
  await page.goto(`${BASE}/`);
  const text = (await page.locator('body').innerText()).toLowerCase();
  expect(text).not.toMatch(/lorem ipsum|placeholder|get started by editing/);
});

test('login, read, write, logout', async ({ page }) => {
  test.skip(!USER || !PASS, 'set TEST_USER_EMAIL and TEST_USER_PASSWORD');
  await page.goto(`${BASE}/login`); // adapt route
  // TODO: fill with the project's real selectors (prefer data-testid)
  // await page.getByTestId('email').fill(USER);
  // await page.getByTestId('password').fill(PASS);
  // await page.getByTestId('submit').click();
  // read: open a page that lists data and assert one row
  // write: perform one create or update and assert it persists after reload
  // logout: assert the session is gone
});

test('auth screen shows an error state when the API fails', async ({ page }) => {
  await page.route('**/api/**', (route) => route.abort());
  await page.goto(`${BASE}/login`); // adapt route
  await page.waitForTimeout(2000);
  const text = (await page.locator('body').innerText()).toLowerCase();
  expect(text, 'must not stay on an endless loading state').not.toMatch(/^\s*(loading|memuat)\.*\s*$/);
});

test('keyboard: Tab reaches controls and Space/Enter activate them', async ({ page }) => {
  await page.goto(`${BASE}/`);
  await page.keyboard.press('Tab');
  const focused = await page.evaluate(() => document.activeElement?.tagName);
  expect(focused).toBeTruthy();
  // TODO: for each interactive component, focus it and press Enter and Space, then assert its state changed
});
