import {chromium} from '@playwright/test';

(async () => {
  const browser = await chromium.launch({headless: true});
  const page = await browser.newPage({viewport: {width: 1440, height: 900}});
  const errors: string[] = [];
  const logs: string[] = [];
  page.on('console', msg => {
    const text = msg.text();
    logs.push(text);
    if (msg.type() === 'error') errors.push(text);
  });
  page.on('pageerror', err => errors.push(String(err)));
  await page.goto('http://localhost:3000/', {waitUntil: 'networkidle', timeout: 120000});
  await page.waitForTimeout(5000);
  await page.screenshot({path: 'C:/Users/Aiman/Desktop/pfe/web/screenshots/dashboard.png', fullPage: true});
  console.log('URL', page.url());
  console.log('Title', await page.title());
  console.log('Console logs count', logs.length);
  console.log('Errors count', errors.length);
  console.log('First logs', logs.slice(0, 20));
  console.log('First errors', errors.slice(0, 20));
  await browser.close();
})();
