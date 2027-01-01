// 换网站以前的地址，每个放一页小小的跳转，以前发到群里的链接照样能开
import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { contests, href } from '../lib/book';
import { before, GITHUB, page } from '../lib/paths.mjs';

export async function getStaticPaths() {
  const docs = (await getCollection('docs')).map((e) => e.id);
  const people = (await getCollection('people')).map((e) => `training/${e.id}.md`);
  const moved = new Map([...docs, ...people].map((path) => [before(path), href(page(path)!)]));
  // 长复盘以前叫 review，题解还叫 solutions
  for (const { id } of await getCollection('long'))
    moved.set(`vp/${id.replace('long', 'review')}.html`, href(`/vp/${id}/`));
  moved.set('training/imper0r.html', href('/members/kingofscout/'));
  moved.set('templates/review.html', href('/docs/playbook/report/'));
  const stress = contests.at(5)!.id;
  moved.set(`vp/${stress}/对拍/index.html`, `${GITHUB}/tree/main/vp/${stress}/对拍`);
  return [...moved].map(([old, to]) => ({ params: { old }, props: { to } }));
}

export const GET: APIRoute = ({ props: { to } }) =>
  new Response(
    `<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>换地方了</title>` +
      `<link rel="canonical" href="${to}"><meta http-equiv="refresh" content="1; url=${to}">` +
      `<script>location.replace(${JSON.stringify(to)} + location.hash)</script>` +
      `<p>这一页换地方了：<a href="${to}">${to}</a></p></html>`,
  );
