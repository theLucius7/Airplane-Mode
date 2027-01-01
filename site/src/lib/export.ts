// 导出：一段直接发到群里的话，一份贴给 AI 或存档的 Markdown。和页面用的是同一份数据，不另外写。
import type { CollectionEntry } from 'astro:content';
import { asof, contestUrl, hm, members, memberUrl, plan, rateOf, rule, stuck, todo, word, type Contest } from './book';
import { SITE } from './paths.mjs';

type Review = CollectionEntry<'reviews'>['data'];
const origin = new URL(SITE).origin;
const cell = (v: unknown) =>
  String(v ?? '')
    .replace(/\|/g, '\\|')
    .replace(/\s+/g, ' ')
    .trim() || '—';
const grid = (head: string[], rows: unknown[][]) =>
  [head, head.map(() => '---'), ...rows].map((r) => `| ${r.map(cell).join(' | ')} |`).join('\n');
const score = (c: Contest) =>
  `过 ${c.solved.length}/${c.problems} 题，罚时 ${c.penalty}；` +
  c.boards.map((b) => `${b.name} ${b.rank}/${b.teams}${b.zone && `（${b.zone}）`}`).join('，');

export const contestText = (c: Contest, r?: Review) =>
  [
    `${c.day} ${c.name}`,
    score(c),
    ...(r ? [r.title, '', '下一场做：', ...r.next.map((n, i) => `${i + 1}. ${n.when}（${n.who}）：${n.do}`)] : []),
    '',
    origin + contestUrl(c),
  ].join('\n');

export function contestMarkdown(c: Contest, r?: Review, body = '') {
  const parts = [
    `# ${c.day} ${c.name}${r ? `：${r.title}` : ''}`,
    `${score(c)}。首交通过 ${c.first_try}/${c.solved.length}，被拒 ${c.rejected} 发，最长 ${c.gap} 分钟没有通过。`,
  ];
  if (r?.sub) parts.push(r.sub);
  if (r) {
    parts.push(`## 下一场做这 ${r.next.length} 件事`);
    if (r.last_time) parts.push(r.last_time);
    parts.push(
      r.next.map((n, i) => `${i + 1}. **${n.when}**（${n.who}）：${n.do}。怎么算做到：${n.check}。`).join('\n'),
    );
  }
  if (c.submissions.length) {
    const rows = c.submissions.map((s) => [
      hm(s.at),
      s.p,
      s.who + (s.basis === '推断' ? '（推断）' : ''),
      s.verdict,
      s.cause,
      s.counter,
      s.guard,
    ]);
    parts.push('## 逐发提交', grid(['赛时', '题', '谁', '结果', '错因', '反例', '哪一步能拦下'], rows));
  }
  if (c.issues.length) {
    const rows = c.issues.map((i) => [
      hm(i.from) + (i.to ? `–${hm(i.to)}` : ''),
      (i.good ? '做得好：' : '') + i.kind,
      i.rule && rule(i.rule),
      i.p.join(' '),
      i.team ? '全队' : i.who.join('、'),
      i.what,
      i.cost,
      i.next,
    ]);
    parts.push('## 录屏里发现的', grid(['赛时', '什么事', '守则', '题', '涉及', '经过', '代价', '下次'], rows));
  }
  const problems = [...c.list].sort((a, b) => (b.rate ?? -1) - (a.rate ?? -1));
  parts.push(
    '## 每道题，和谁补了',
    grid(
      ['题', '题名', rateOf(c), '大类', '赛中', ...members],
      problems.map((q) => [
        q.p,
        q.name,
        q.share,
        q.topic,
        q.solved ? '过' : stuck(q, c),
        ...members.map((m) => word(q, m)),
      ]),
    ),
  );
  if (r) {
    parts.push(
      '## 三个人',
      members
        .map(
          (m) =>
            `- **${m}**：${r.people[m as keyof Review['people']].good}${r.people[m as keyof Review['people']].fix}`,
        )
        .join('\n'),
    );
    parts.push(`最值得保留：${r.keep}`, `最可惜：${r.regret}`);
  }
  if (body.trim()) parts.push(body.trim());
  return [...parts, `来源：${origin + contestUrl(c)}`].join('\n\n') + '\n';
}

export const memberText = (m: string) =>
  [
    `${m} 现在做这几道（截至 ${asof}）`,
    ...plan(m).now.map((t, i) =>
      [`${i + 1}. ${t.short} ${t.p} ${t.name}，${t.limit ? `限时 ${t.limit} 分钟，` : ''}${t.now}`, t.what, t.link]
        .filter(Boolean)
        .join('\n   '),
    ),
    '',
    origin + memberUrl(m),
  ].join('\n');

export const memberMarkdown = (m: string) =>
  [
    `# ${m} 的待办（截至 ${asof}）`,
    grid(
      ['题', '题名', '大类', '排在哪', '练什么', '限时', '现在', '链接'],
      todo
        .filter((t) => t.who === m)
        .map((t) => [
          `${t.short} ${t.p}`,
          t.name,
          t.topic,
          t.place ? `第 ${t.place} 道` : t.round || t.level,
          t.what,
          t.limit && `${t.limit} 分钟`,
          t.now,
          t.link,
        ]),
    ),
    `来源：${origin + memberUrl(m)}`,
  ].join('\n\n') + '\n';
