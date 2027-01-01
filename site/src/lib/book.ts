// 网页用到的全部数据从这里进。tools/ledger.py export 已经查过错、算好数，这里只取用，不重算。
import data from '../data/book.json';
import { BASE } from './paths.mjs';

/** 一个人和一道题：赛中自己写过、赛后补过、交过没过、赛中队友写过、没碰、不在 Codeforces 上查不到 */
export type State = 'ac' | 'up' | 'bad' | 'mate' | 'none' | 'blind';
export interface Problem {
  p: string;
  name: string;
  link: string;
  topic: string;
  kind: string;
  rate: number | null;
  share: string;
  tier: '' | '签到' | '中档' | '难';
  solved: boolean;
  at: number | null;
  by: string;
  basis: string;
  wrong: number;
  /** 没过的停在哪：没读、读了没写、写了没交、交了没过 */
  stop: string;
  /** 赛时谁先说出关键一步 */
  ideas: string[];
  ideaBasis: string;
  /** 没过的题要会什么，一句话，不剧透 */
  learn: string;
  who: Record<string, State>;
  /** 该补的：赛中没过，第一张榜上 5% 以上的队过了 */
  due: boolean;
  owes: string[];
}
export interface Submission {
  n: number;
  at: number;
  p: string;
  verdict: string;
  bad: boolean;
  test: string;
  who: string;
  basis: string;
  note: string;
  cause: string;
  counter: string;
  guard: string;
}
export interface Issue {
  n: number;
  kind: string;
  good: boolean;
  rule: string;
  means: string;
  from: number;
  to: number | null;
  p: string[];
  who: string[];
  team: boolean;
  what: string;
  cost: string;
  next: string;
  basis: string;
}
export interface Screen {
  from: number;
  to: number;
  what: string;
  who: string;
}
export interface Contest {
  id: string;
  date: string;
  day: string;
  name: string;
  code: string;
  problems: number;
  minutes: number;
  start: { at: string; basis: string } | null;
  partial: string;
  detailed: boolean;
  solved: string[];
  penalty: number;
  rejected: number;
  first_try: number;
  gap: number;
  span: [number, number] | null;
  boards: { name: string; rank: number; teams: number; percent: number; zone: string; final?: boolean }[];
  occupancy: { minutes: number; kind: string; problem: string } | null;
  /** 第一次看榜的赛时 */
  look: string | null;
  list: Problem[];
  ups: Record<string, number>;
  submissions: Submission[];
  issues: Issue[];
  screen: Screen[];
}
export interface Todo {
  who: string;
  key: string;
  vp: string;
  short: string;
  p: string;
  name: string;
  link: string;
  topic: string;
  medal: string;
  /** 多少队过了。专项题没有 */
  share: string;
  level: '补题' | '选做' | '讲题' | '专项';
  /** 在补题队列里排第几，没排进去是 0 */
  place: number;
  /** 放久了，从队列里降下来的 */
  late: boolean;
  round: string;
  what: string;
  limit: string;
  status: '过了' | '要重写' | '交过没过' | '没做' | '没讲' | '没记录' | '自己记';
  /** 现在怎么样了，写成一句：12-28 一发过，交过 3 发没过 */
  now: string;
  note: string;
}
interface Book {
  members: string[];
  asof: string;
  targets: Record<'first_try' | 'rejected' | 'longest_gap' | 'occupancy' | 'first_board_look', string>;
  topics: string[];
  causes: string[];
  rules: Record<string, string>;
  totals: Record<
    string,
    { solved: number; rejected: number; first: number; base: number; ups: number; sure: [number, number] }
  >;
  contests: Contest[];
  queue: { since: string; now: number; drop_after: number };
  todo: Todo[];
}

export const book = data as unknown as Book;
export const { members, contests, todo, topics, rules } = book;
export const latest = contests.at(-1)!;
/** 补题记录取到哪天：12-29 */
export const asof = book.asof.slice(5, 10);

/** 站内链接都从这里出 */
export const href = (to: string) => BASE + to;
export const contestUrl = (c: Contest) => href(`/vp/${c.id}/`);
export const memberUrl = (m: string) => href(`/members/${m.toLowerCase()}/`);

/** 秒数写成赛时：5070 → 1:24 */
export const hm = (s: number) => `${Math.floor(s / 3600)}:${String(Math.floor(s / 60) % 60).padStart(2, '0')}`;
/** 标题按标点切开，窄屏上整句换行，不从词中间断 */
export const phrases = (s: string) => s.match(/[^，。；：]+[，。；：]?/g) ?? [s];
/** 还在等三个人确认的守则记成 待1、待2，显示时写全 */
export const rule = (k: string) => (k.startsWith('待') ? `待确认守则 ${k.slice(1)}` : `守则 ${k}`);

/** 一道题全队怎么样了，给题号格子上色用 */
export const team = (q: Problem): State => {
  const all = Object.values(q.who);
  return q.solved ? 'ac' : all.includes('up') ? 'up' : all.includes('bad') || q.wrong ? 'bad' : 'none';
};
export const TEAM: Record<State, string> = {
  ac: '赛中过',
  up: '赛后有人补过',
  bad: '交过没过',
  mate: '',
  none: '没交',
  blind: '',
};
export const MINE: Record<State, string> = {
  ac: '赛中自己写过',
  mate: '赛中队友写过',
  up: '赛后补过',
  bad: '自己交过没过',
  none: '没碰过',
  blind: '不在 Codeforces 上，没记录',
};
const WORD: Record<State, string> = {
  ac: '自己写',
  mate: '队友过',
  up: '补过',
  bad: '没过',
  none: '没补',
  blind: '没记录',
};
/** 表里用的两三个字。难题没碰不算欠，写“—” */
export const word = (q: Problem, m: string) => (q.who[m] === 'none' && !q.owes.includes(m) ? '—' : WORD[q.who[m]]);

/** 没过的题赛中到了哪一步 */
export const stuck = (q: Problem, c: Contest) =>
  q.wrong ? `交了 ${q.wrong} 发没过` : q.stop || (c.detailed ? '没交' : '没过');
/** 通过率按哪种榜算的 */
export const rateOf = (c: Contest) => (c.boards[0]?.final ? '正式队通过率' : '榜上通过率');

export type Found = Issue & { c: Contest };
/** 全部场次的录屏问题 */
export const issues: Found[] = contests.flatMap((c) => c.issues.map((i) => ({ ...i, c })));
/** 全部该补的题，新的场在前，好过的在前 */
export const missed = contests
  .flatMap((c) => c.list.filter((q) => q.due).map((q) => ({ ...q, c })))
  .sort((a, b) => b.c.date.localeCompare(a.c.date) || b.rate! - a.rate!);
/** 一个人该补的里面补过几道。不在 Codeforces 上的查不到，不数 */
export const caught = (m: string) => {
  const mine = missed.filter((q) => q.who[m] !== 'blind');
  return { all: mine.length, done: mine.filter((q) => q.who[m] === 'up').length };
};

/** 一种问题在各场出现过几次。做得好的在前，最近还在出现的在前 */
export const tally = (rows: Found[]) =>
  [...new Set(rows.map((r) => r.kind))]
    .map((kind) => {
      const at = rows.filter((r) => r.kind === kind);
      const by = contests.map((c) => at.filter((r) => r.c === c).length);
      return {
        kind,
        good: at[0].good,
        rule: at[0].rule,
        means: at[0].means,
        by,
        n: at.length,
        games: by.filter(Boolean).length,
        last: by.findLastIndex(Boolean),
      };
    })
    .sort((a, b) => Number(b.good) - Number(a.good) || b.last - a.last || b.games - a.games || b.n - a.n);

/** 待办的状态用哪种格子 */
export const mark = (t: Todo): State => (t.status === '过了' ? 'up' : t.status === '交过没过' ? 'bad' : 'none');
export const done = (list: Todo[]) => list.filter((t) => t.status === '过了').length;
/** 一个人的待办分开看：现在做的、排在后面的、不急的、专项题单 */
export const plan = (m: string) => {
  const mine = todo.filter((t) => t.who === m),
    line = mine.filter((t) => t.place);
  return {
    now: line.slice(0, book.queue.now),
    wait: line.slice(book.queue.now),
    spare: mine.filter((t) => !t.place && !t.round && t.status !== '过了'),
    drills: mine.filter((t) => t.round),
  };
};
