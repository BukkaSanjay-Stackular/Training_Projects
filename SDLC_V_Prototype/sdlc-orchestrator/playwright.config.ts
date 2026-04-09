import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './playwright-tests',
  outputDir: './playwright-results',
  reporter: [
    ['json', { outputFile: 'playwright-results/report.json' }],
    ['html', { outputFolder: 'playwright-results/html' }],
    ['list']
  ],
  use: {
    baseURL: process.env.BASE_URL || 'http://localhost:5173',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    trace: 'retain-on-failure',
    headless: true
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } }
  ]
});
