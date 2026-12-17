import { defineConfig } from 'astro/config';
import sitemap from '@astrojs/sitemap';

export default defineConfig({
  site: 'https://aeo-api.github.io',
  integrations: [sitemap()],
  markdown: { shikiConfig: { theme: 'github-dark-dimmed', wrap: true } },
});
