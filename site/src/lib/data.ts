// 网页用的数，全部从仓库里取。成绩和补题由 tools/site_data.py 照台账算好，这里只读，不再算分。
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { parse } from 'yaml';

/** 一道题在一场里的样子 */
export interface Cell {
  letter: string;
  state: 'ok' | 'bad' | 'none'; // 过了、交了没过、没交
  time: string; // 第一次通过的赛时，h:mm
  minute: number | null;
  by: string; // 谁写的
  rejected: number; // 通过前被拒几发，没过的题是一共被拒几发
  onScreen: string; // 这道题的文件在录屏里露出来多久，分:秒
  label: string; // 平时的叫法，比如 12-15 A。专项题是 24 昆明 J
  name: string;
  kind: string; // 大类
  know: string; // 要会什么
  stop: string; // 赛时停在哪一步
  idea: string; // 谁想出来的
  passed: number; // 正式队过了几支
  rate: number | null; // 正式队通过率，百分数
  url: string;
}
/** 一道题在一个人那里到哪了 */
export interface Progress {
  status: '已过' | '未过' | '没交' | '没记录';
  date: string;
  rejected: number;
  own: boolean; // 计不计入个人。账号过了但代码是队友的不算
  how: string; // 怎么过的：独立、看提示、看题解。没问到就是空的
}
/** 一个人看一场时，每道题的状态：自己写过、赛后补过、队里过了、还欠着、不用管 */
export type Mine = 'ok' | 'up' | 'mate' | 'owe' | 'none';
export interface Board {
  name: string;
  rank: number;
  teams: number;
  percent: number;
  zone: string;
  medals?: number[]; // 金银铜末位各是第几名
}
export interface Contest {
  id: string;
  date: string;
  name: string;
  code: string;
  url: string; // 在 Codeforces 上的地址，别处的场是空的
  page: string; // 在旧网页上先看哪一页：有复盘就是复盘，没有就是事实页
  written: boolean; // 复盘写了没有
  minutes: number;
  detailed: boolean; // 有没有逐条提交
  checked: boolean; // 成绩和平台的榜单核对过没有
  pending: number; // 还有几发没认出作者
  solved: string[]; // 按通过先后
  penalty: number;
  rejected: number;
  first: number;
  gap: number;
  span: [number, number] | null; // 最长无通过从第几分钟到第几分钟
  boards: Board[];
  screen: { occupancy?: { minutes: number; kind: string; problem: string } | null; first_board_look?: string | null; note?: string };
  recording: { file: string; offset: string } | null;
  cells: Cell[];
  subs: { no: number; minute: number; letter: string; verdict: string; test: string; by: string }[];
  people: Record<string, { solved: number | null; rejected: number | null }>; // null 是还没认出作者
  mine: Record<string, Mine[]>;
  ups: Record<string, Record<string, Progress>>; // 题号 → 账号 → 赛后补到哪了
}
/** 没过的中档题，和三个人各到哪了 */
export type Mid = Omit<Cell, 'state' | 'time' | 'minute' | 'by' | 'rejected' | 'onScreen'> & { contest: string; who: Record<string, Progress> };
/** 补题队列里的一道。extra 是专项题 */
export type Task = Omit<Mid, 'who'> & { progress: Progress; extra: boolean };
export interface Person {
  main: number;
  rejected: number;
  first: number;
  firstOf: number;
  upsolved: number;
  kinds: Record<string, [number, number, number]>; // 赛时写出、赛时想出、赛后补过的新题
  left: number; // 中档题还差几道
  queue: Task[]; // 前 atOnce 道是现在做的
  late: Task[]; // 放久了，降为选做
  drills: { code: string; name: string; url: string; tier: string; note: string }[];
}
interface Data {
  members: string[];
  targets: Record<string, string>;
  upsolvesAsOf: string;
  atOnce: number; // 每人同时做几道
  contests: Contest[];
  mid: Mid[];
  upsolveSpeed: { days: number; within: number; later: number };
  people: Record<string, Person>;
}

const REPO = path.resolve('..');
if (!fs.existsSync(path.join(REPO, 'data/contests.json'))) throw new Error('要在仓库的 site/ 目录里跑，现在找不到 ../data/contests.json');

const data: Data = JSON.parse(execFileSync('python3', [path.join(REPO, 'tools/site_data.py')], { encoding: 'utf8', maxBuffer: 1 << 26 }));
export const { members, targets, upsolvesAsOf, atOnce, contests, mid, upsolveSpeed, people } = data;

/** 手写的内容在 site/content/ */
export const CONTENT = path.resolve('content');
const yaml = (name: string) => parse(fs.readFileSync(path.join(CONTENT, name), 'utf8'));

/** 一个人的页面上手写的话 */
export interface Words {
  role: string;
  line: string;
  good: { title: string; text: string }[];
  fix: { title: string; state: string; text: string; next: string }[];
  issues: { title: string; seen: Record<string, string>; state: string }[];
  lead: string[];
  weak: string;
  practice: Record<string, number>;
}
export const words: Record<string, Words> = Object.fromEntries(members.map((m) => [m, yaml(`members/${m}.yaml`)]));
/** 首页成绩表最上面的一行：下一场打什么 */
export const plan: { next: { name: string; note: string } } = yaml('plan.yaml');

/** 有没有写成新格式的复盘 */
export const reviewed = (id: string) => fs.existsSync(path.join(CONTENT, 'reviews', id, 'review.md'));

/* ---------- 地址 ---------- */

const BASE = import.meta.env.BASE_URL.replace(/\/$/, '');
export const link = (to: string) => `${BASE}${to}`;
export const REPO_URL = 'https://github.com/theLucius7/Airplane-Mode';
/** 现在的网页，还没搬过来的内容先指到那边 */
export const old = (to: string) => `https://thelucius7.github.io/Airplane-Mode/${to}`;
export const contestLink = (c: Contest) => (reviewed(c.id) ? link(`/vp/${c.id}/`) : old(c.page));
export const memberLink = (m: string) => link(`/team/${m}/`);

/* ---------- 显示 ---------- */

export const color = (m: string) => `var(--color-p${members.indexOf(m) + 1})`;
export const hm = (minute: number) => `${Math.floor(minute / 60)}:${String(Math.floor(minute) % 60).padStart(2, '0')}`;
export const day = (date: string) => date.slice(5, 10);
/** 题格里写的字母。专项题的题号是“24 昆明 J”，取最后的 J */
export const taskLetter = (t: Task) => t.letter.split(' ').at(-1)!;
/** 补题到哪了，一句话 */
export function progressText(p: Progress) {
  if (p.status === '已过' && !p.own) return '要自己重写';
  if (p.status === '已过') return `${day(p.date)} ${p.rejected ? `被拒 ${p.rejected} 发后过` : '一发过'}`;
  if (p.status === '未过') return `交了 ${p.rejected} 发没过`;
  return p.status;
}
/** 补题表里的一格：什么颜色，一句话，一行小字 */
export interface Status {
  kind: 'ok' | 'up' | 'owe' | 'now' | 'none';
  main: string;
  more?: string;
}
export function upStatus(p: Progress, now = false): Status {
  const rejected = p.rejected ? `被拒 ${p.rejected} 发` : '';
  if (p.status === '没记录') return { kind: 'none', main: '没记录' };
  if (p.status === '已过' && p.own) return { kind: 'up', main: `${day(p.date)} 过`, more: rejected || '一发过' };
  const more = p.status === '已过' ? '要自己重写' : rejected;
  return now ? { kind: 'now', main: '现在做', more } : { kind: 'owe', main: p.status === '未过' ? '没过' : '没交', more };
}
/** 守则、承诺和问题的结果用什么颜色 */
export const tone = (state: string) =>
  ({ 做到: 'yes', 做到了: 'yes', 没再出现: 'yes', 做得好: 'yes', 部分: 'half', 没做到: 'no', 没解决: 'no' })[state] ?? 'unknown';
/** 鼠标停在题格上看到的话 */
export function cellTitle(c: Cell, detailed = true) {
  const what = `${c.letter}${c.name ? ` ${c.name}` : ''}：`;
  if (c.state === 'ok') return what + [c.by, c.time].filter(Boolean).join(' ') + (c.rejected ? `，先被拒 ${c.rejected} 发` : c.time ? '，一发过' : '过了');
  return what + (c.state === 'bad' ? `交了 ${c.rejected} 发没过` : detailed ? '没有交' : '没有过');
}
/** 标题里汉字和数字、字母之间的空格不许断行，手机上就不会把“第 59”拆到两行 */
export const keep = (title: string) => title.replace(/(?<=\p{Script=Han}) (?=\P{Script=Han})|(?<=\P{Script=Han}) (?=\p{Script=Han})/gu, '\u00a0');
/** 1 到 99 写成中文数字，后面接量词，所以 2 写“两” */
export function zh(n: number) {
  const digit = '零一二三四五六七八九';
  if (n === 2) return '两';
  return n < 10 ? digit[n] : `${n < 20 ? '' : digit[Math.floor(n / 10)]}十${n % 10 ? digit[n % 10] : ''}`;
}
/** 目标里的数，比如“60 以内”是 60 */
export const goal = (key: string) => parseInt(targets[key], 10);
