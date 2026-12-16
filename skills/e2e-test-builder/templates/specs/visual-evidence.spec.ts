import { test, expect } from '@playwright/test';

// Fill from the design source and DESIGN.md. Keep checks few and meaningful.
const WIDTHS = [375, 1024];
const PAGES: { name: string; path: string; checks: { selector: string; css: Record<string, string> }[] }[] = [
  {
    name: 'home',
    path: '/',
    checks: [
      // { selector: '[data-testid="hero"]', css: { 'border-radius': '0px' } },
    ],
  },
];

for (const p of PAGES) {
  for (const w of WIDTHS) {
    test(`visual ${p.name} @${w}`, async ({ page }, testInfo) => {
      await page.setViewportSize({ width: w, height: 900 });
      await page.goto(p.path);
      await page.waitForLoadState('networkidle');

      await testInfo.attach(`${p.name}-${w}`, {
        body: await page.screenshot({ fullPage: true }),
        contentType: 'image/png',
      });

      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth,
      );
      expect(overflow, 'no horizontal scroll').toBe(false);

      for (const c of p.checks) {
        const el = page.locator(c.selector).first();
        await expect(el).toBeVisible();
        for (const [prop, val] of Object.entries(c.css)) {
          await expect(el).toHaveCSS(prop, val);
        }
      }
    });
  }
}
