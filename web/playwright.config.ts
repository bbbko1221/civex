import {defineConfig} from '@playwright/test';

export default defineConfig({
  use: {headless: true, viewport: {width: 1440, height: 900}},
  projects: [{name: 'chromium', use: {browserName: 'chromium'}}],
});
