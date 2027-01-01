// 读一场的 review.md 和 issues.csv，拆成一节一节，交给 components/contest/ 排成图和卡片。
// 文字都取自 Markdown。认不得的节和小节照普通 Markdown 排，不会丢。
import fs from 'node:fs';
import path from 'node:path';
import { unified } from 'unified';
import remarkParse from 'remark-parse';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import remarkCjk from 'remark-cjk-friendly';
import remarkRehype from 'remark-rehype';
import rehypeRaw from 'rehype-raw';
import rehypeKatex from 'rehype-katex';
import rehypeStringify from 'rehype-stringify';
import { toString as text } from 'mdast-util-to-string';
import { CONTENT, contests, members } from './data';
import type { Mark, Timeline } from './figures';

type Node = any; // mdast 的节点
/** 表格里的一格：纯文字和排好的 HTML */
export interface TCell {
  text: string;
  html: string;
}
/** 一节或一个小节。标题写成“编号 节名：这一场的一句发现” */
export interface Part {
  no: string;
  name: string;
  line: string;
  title: string;
  nodes: Node[];
  subs: Part[];
}
/** 录屏里的一个时刻，issues.csv 的一行 */
export interface Moment extends Mark {
  second: number; // 在录屏的第几秒
  at: string; // 在录屏里的位置，h:mm:ss
  seen: string;
  cost: string;
  act: string; // 下次怎么做，值得留下的没有这几样
  who: string;
  how: string;
  state: string;
}

/** 公式后面的标点会自己掉到下一行行首。把它和公式的最后一块包在一起，不许断开 */
const glue = () => (tree: Node) => {
  const span = (className: string, children: Node[]) => ({ type: 'element', tagName: 'span', properties: { className: [className] }, children });
  (function walk(node: Node) {
    (node.children ?? []).forEach((c: Node, i: number, all: Node[]) => {
      const box = c.properties?.className?.includes?.('katex') && c.children.at(-1), next = all[i + 1];
      const mark = box && next?.type === 'text' && next.value.match(/^[，。；：、）？！”]+/);
      if (mark) {
        box.children.push(span('whitespace-nowrap', [box.children.pop(), span('after-math', [{ type: 'text', value: mark[0] }])]));
        next.value = next.value.slice(mark[0].length);
      }
      walk(c);
    });
  })(tree);
};

const parser = unified().use(remarkParse).use(remarkGfm).use(remarkMath).use(remarkCjk);
const writer = unified()
  .use(remarkRehype, { allowDangerousHtml: true })
  .use(rehypeRaw)
  .use(rehypeKatex, { output: 'html' })
  .use(glue)
  .use(rehypeStringify);

/** 带引号的 CSV。公式里有逗号，不能直接按逗号拆 */
function csv(source: string) {
  const out: string[][] = [[]];
  for (const [, quoted, plain, end] of source.replaceAll('\r', '').matchAll(/(?:"((?:[^"]|"")*)"|([^,\n]*))(,|\n|$)/g)) {
    out.at(-1)!.push(quoted?.replaceAll('""', '"') ?? plain);
    if (end === '\n') out.push([]);
  }
  const [head, ...rows] = out.filter((r) => r.length > 1);
  return rows.map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}
const seconds = (t: string) => t.split(':').reduce((a, b) => a * 60 + +b, 0) * (t.split(':').length === 2 ? 60 : 1);
const hms = (s: number) => [Math.floor(s / 3600), ...[s / 60, s].map((x) => String(Math.floor(x) % 60).padStart(2, '0'))].join(':');
const find = (nodes: Node[], type: string): Node => nodes.find((n) => n.type === type);

export type Review = ReturnType<typeof readReview>;
export function readReview(id: string) {
  const dir = path.join(CONTENT, 'reviews', id), file = (name: string) => path.join(dir, name);
  const source = fs.readFileSync(file('review.md'), 'utf8');
  const contest = contests.find((c) => c.id === id);
  if (!contest) throw new Error(`content/reviews/${id} 不是台账里的场次，先在 data/contests.json 登记`);
  const issues = fs.existsSync(file('issues.csv')) ? csv(fs.readFileSync(file('issues.csv'), 'utf8')).filter((r) => r['场次'] === id) : [];
  const timeline: Timeline | null = fs.existsSync(file('timeline.json')) ? JSON.parse(fs.readFileSync(file('timeline.json'), 'utf8')) : null;

  // ---------- 转成 HTML ----------
  const good = new Set(issues.filter((r) => r['类别'] === '留下').map((r) => r['编号']));
  // 正文里的（[6](#p6)）排成圆编号，点了跳到录屏里的那个时刻
  const badges = (h: string) =>
    h
      .replace(/<a href="#p(\d+)">\d+<\/a>/g, (_, n) => `<a class="dot-no badge ${good.has(n) ? 'badge-success' : 'badge-neutral'} hover:badge-primary hover:no-underline" href="#p${n}" aria-label="看录屏里的第 ${n} 个时刻">${n}</a>`)
      .replace(/（((?:<a class="dot-no[^>]*>\d+<\/a>、?)+)）/g, (_, x) => `<span class="mx-1 inline-flex gap-1">${x.replace(/、/g, '')}</span>`);
  const run = (node: Node) => badges(writer.stringify(writer.runSync(node) as any)).replaceAll('<table>', '<table class="table">');
  const html = (nodes: Node[]) => run({ type: 'root', children: nodes });
  // 一段里的几个字要包成一段再转。直接转会在每个元素前后多出换行，中文里就是多余的空格
  const line = (nodes: Node[]) => run({ type: 'paragraph', children: nodes }).replace(/^<p>|<\/p>$/g, '').trim();
  const inline = (source: string) => {
    const p = parser.parse(source).children[0] as Node;
    return p ? line(p.children) : '';
  };
  const rows = (part: Part): TCell[][] => {
    const table = find(part.nodes, 'table') ?? find(find(part.nodes, 'data')?.nodes ?? [], 'table'); // 先找手写的表，再找脚本填的
    if (!table) throw new Error(`${id} 的“${part.title}”里没有表`);
    return table.children.slice(1).map((r: Node) => r.children.map((c: Node) => ({ text: text(c), html: line(c.children) })));
  };
  const paragraphs = (part: Part): string[] =>
    part.nodes.filter((n) => n.type === 'paragraph' && !n.children.some((c: Node) => c.type === 'image')).map((n) => line(n.children));

  // ---------- 拆 ----------
  const top: Part = { no: '', name: '', line: '', title: '', nodes: [], subs: [] }, sections: Part[] = [];
  let section = top, part = top, data: Node = null;
  for (const n of parser.parse(source).children as Node[]) {
    // <!-- data:begin 名字 --> 和 <!-- data:end 名字 --> 之间的是脚本填的表，收成一块
    const mark = n.type === 'html' && n.value.match(/^<!-- data:(begin|end) .+? -->$/);
    if (mark) {
      data = mark[1] === 'begin' ? { type: 'data', nodes: [] } : null;
      if (data) part.nodes.push(data);
    } else if (data) data.nodes.push(n);
    else if (n.type === 'heading' && n.depth <= 3) {
      const title = text(n), [, no = '', name, found = ''] = title.match(/^(?:(\d+) )?([^：]+)(?:：(.*))?$/)!;
      if (n.depth === 1) {
        top.title = title;
        continue;
      }
      part = { no, name, line: found, title, nodes: [], subs: [] };
      if (n.depth === 2) sections.push((section = part));
      else section.subs.push(part);
    } else part.nodes.push(n);
  }
  const get = (name: string) => sections.find((s) => s.name === name);

  // ---------- 录屏里的时刻 ----------
  const offset = contest.recording ? seconds(contest.recording.offset) : 0;
  const moments: Moment[] = issues.map((r) => {
    const t = seconds(r['赛时']);
    return {
      no: +r['编号'],
      minute: t / 60,
      time: r['赛时'],
      name: r['短名'],
      good: r['类别'] === '留下',
      second: t + offset,
      at: hms(t + offset),
      seen: inline(r['看到什么']),
      cost: inline(r['代价']),
      act: inline(r['动作']),
      who: r['谁'],
      how: inline(r['怎么验']),
      state: r['状态'],
    };
  });

  // ---------- 下一场之前，每个人改哪一件事 ----------
  const mine = get('下一场之前')?.subs.find((s) => s.name.startsWith('三个人'));
  const fix = Object.fromEntries(
    (mine ? rows(mine) : []).map(([who, what, how, lead]) => [who.text, { what: what.html, how: how.html, lead: lead.html }]),
  );
  for (const m of members) if (mine && !fix[m]) throw new Error(`${id} 的“${mine.title}”里没有 ${m}`);

  return { contest, source, top, sections, get, moments, timeline, fix, html, line, rows, paragraphs, find, text };
}
