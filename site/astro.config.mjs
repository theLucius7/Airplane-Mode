import { defineConfig } from 'astro/config';
import tailwindcss from '@tailwindcss/vite';

// 新网页先放在现在网址下面的 new/ 里，旧网页不动。
export default defineConfig({
  site: 'https://thelucius7.github.io',
  base: '/Airplane-Mode/new',
  trailingSlash: 'always',
  build: { assets: 'assets' },
  devToolbar: { enabled: false },
  vite: { plugins: [tailwindcss()] },
});
