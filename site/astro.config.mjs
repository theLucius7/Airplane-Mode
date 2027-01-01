import { defineConfig } from 'astro/config';
import { unified } from '@astrojs/markdown-remark';
import { rehypePlugins, remarkPlugins } from './src/lib/markdown.mjs';
import { deadLinks } from './src/lib/dead-links.mjs';

export default defineConfig({
  site: 'https://thelucius7.github.io',
  base: '/Airplane-Mode',
  integrations: [deadLinks],
  markdown: {
    shikiConfig: {
      themes: { light: 'github-light', dark: 'github-dark' },
      defaultColor: 'light-dark()',
    },
    // Astro 7 默认的 Markdown 引擎不认 remark 插件，公式要显式用 unified()
    processor: unified({ smartypants: false, remarkPlugins, rehypePlugins }),
  },
});
