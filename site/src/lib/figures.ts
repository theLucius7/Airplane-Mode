// 几张自己画的图：首页的名次曲线、单场页的时间线、名次标尺、每场被拒的小柱子。
// 都在构建时画成 SVG，颜色用网页的变量。宽度不同字号和排法不同，所以同一张图按三种宽度各画一次，见 Figure.astro。
import { cellTitle, color, hm, type Board, type Contest } from './data';

/** 一场的时间线，从录屏抽帧和榜单算出来，放在 content/reviews/<场次>/timeline.json */
export interface Timeline {
  rank: [number, number][]; // 从第几分钟起是第几名
  screen: Record<string, Record<string, [number, number][]>>; // 题号 → 谁的文件 → 在屏幕上的几段（分钟）。“榜”是在看榜或题目列表
}
/** 时间线上的一个编号，指到录屏里的一个时刻 */
export interface Mark {
  no: number;
  minute: number;
  time: string;
  name: string;
  good: boolean;
}
export interface Size {
  w: number;
  cls: 'wide' | 'mid' | 'phone';
  fs: number;
}

const f = (x: number) => +x.toFixed(1);
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const open = (s: Size, h: number, label: string) =>
  `<svg class="fig" data-w="${s.cls}" viewBox="0 0 ${s.w} ${h}" width="${s.w}" height="${h}" role="img" aria-label="${esc(label)}">`;
const short = (b: Board) => b.name.replace(/（.*/, '');

/** 某一分钟的名次 */
const rankAt = (rank: Timeline['rank'], m: number) => rank.reduce((r, [t, v]) => (t <= m ? v : r), rank[0][1]);
/** 名次的阶梯线 */
function steps(rank: Timeline['rank'], X: (m: number) => number, Y: (r: number) => number, end: number) {
  const d = rank.map(([t, r], i) => (i ? `H${f(X(t))}V${f(Y(r))}` : `M${f(X(t))} ${f(Y(r))}`)).join('');
  return `${d}H${f(X(end))}`;
}
/** 曲线上值得标数字的拐点：来回超过 need 名才算。最后一个和终场差不多就不标，终场另外写 */
function turns(rank: Timeline['rank'], need: number) {
  const out: [number, number][] = [];
  let ext = rank[0], dir = 0;
  for (const p of rank.slice(1)) {
    if (!dir) {
      if (Math.abs(p[1] - ext[1]) >= need) [dir, ext] = [Math.sign(p[1] - ext[1]), p];
    } else if ((p[1] - ext[1]) * dir > 0) ext = p;
    else if ((ext[1] - p[1]) * dir >= need) [dir, ext] = [-dir, (out.push(ext), p)];
  }
  return Math.abs(ext[1] - rank[rank.length - 1][1]) >= need / 2 ? [...out, ext] : out;
}
/** 画得下的牌线，和名次轴的两头 */
function axis(rank: Timeline['rank'], b: Board) {
  const all = rank.map(([, r]) => r), worst = Math.max(...all);
  const lines = (b.medals ?? []).map((r, i) => ({ r, name: '金银铜'[i] })).filter((m) => m.r <= worst);
  return { lines, lo: Math.min(...all, ...lines.map((m) => m.r)) - 4, hi: worst + 4 };
}
const cross = (x: number, y: number, q: number) => `M${f(x - q)} ${f(y - q)}l${2 * q} ${2 * q}m0 ${-2 * q}l${-2 * q} ${2 * q}`;
const isBad = (v: string) => v !== 'AC' && v !== 'CE';

/** 首页色带里的名次曲线：过题的方块落在曲线上，被拒的叉在下面一行 */
export function track(c: Contest, t: Timeline, s: Size) {
  const phone = s.cls === 'phone', mid = s.cls === 'mid';
  const [h, box, pad] = phone ? [232, 22, 12] : mid ? [270, 27, 16] : [300, 30, 16];
  const top = 40, foot = h - 26, lane = foot - 20, bottom = lane - 20, end = c.minutes;
  const b = c.boards[0], { lines, lo, hi } = axis(t.rank, b), final = t.rank[t.rank.length - 1][1];
  const X = (m: number) => pad + (m / end) * (s.w - 2 * pad), Y = (r: number) => top + ((r - lo) / (hi - lo)) * (bottom - top);
  const soft = 'fill="var(--color-on-band)"', white = 'fill="#fff"', pink = '#ffd0c9';
  const o = [open(s, h, `${c.name}这一场折合${short(b)}的名次曲线，终场第 ${final} 名，${c.solved.map((p) => `${p} 在 ${c.cells.find((q) => q.letter === p)!.time} 通过`).join('，')}`)];
  for (const m of lines) {
    o.push(`<line x1="${X(0)}" x2="${X(end)}" y1="${f(Y(m.r))}" y2="${f(Y(m.r))}" stroke="#fff" stroke-opacity=".38"/>`);
    o.push(`<text x="${f(X(end * (phone ? 0.88 : 0.92)))}" y="${f(Y(m.r) - 7)}" text-anchor="end" font-size="${s.fs}" ${soft}>${m.name}牌线 ${m.r}</text>`);
  }
  o.push(`<text x="${X(0)}" y="14" font-size="${s.fs}" ${soft}>折合${short(b)}的名次，越高越好</text>`);
  const d = steps(t.rank, X, Y, end);
  o.push(`<path d="${d}V${foot}H${f(X(t.rank[0][0]))}Z" fill="#fff" fill-opacity=".1"/><path d="${d}" fill="none" stroke="#fff" stroke-width="2.5" stroke-linejoin="round"/>`);
  if (c.span && c.gap >= 60) {
    const x1 = X(c.span[0]) + box, x2 = X(c.span[1]) - box * 0.8, y = Y(lo + (hi - lo) * 0.24);
    o.push(`<path d="M${f(x1)} ${f(y - 5)}V${f(y + 5)}M${f(x1)} ${f(y)}H${f(x2)}M${f(x2)} ${f(y - 5)}V${f(y + 5)}" stroke="#fff" stroke-width="1.5" fill="none"/>`);
    o.push(`<text x="${f((x1 + x2) / 2)}" y="${f(y - 9)}" text-anchor="middle" font-size="${s.fs + 2}" font-weight="700" ${white}>${c.gap} 分钟没有通过</text>`);
    const worst = t.rank.filter(([m]) => m >= c.span![0] && m < c.span![1]).reduce((a, p) => (p[1] >= a[1] ? p : a), [0, 0]);
    if (worst[1]) o.push(`<text x="${f(X(worst[0]))}" y="${f(Y(worst[1]) + 17)}" text-anchor="middle" font-size="${s.fs + 1}" font-weight="700" ${white}>${worst[1]}</text>`);
  }
  for (const p of c.solved) {
    const q = c.cells.find((x) => x.letter === p)!, x = X(q.minute!), y = Y(rankAt(t.rank, q.minute!));
    o.push(`<g><title>${esc(cellTitle(q))}，当时第 ${rankAt(t.rank, q.minute!)} 名</title><rect x="${f(x - box / 2)}" y="${f(y - box / 2)}" width="${box}" height="${box}" rx="4" fill="#fff"/><text x="${f(x)}" y="${f(y + box * 0.19)}" text-anchor="middle" font-size="${f(box * 0.56)}" font-weight="700" fill="var(--color-secondary)">${p}</text>`);
    o.push((phone ? '' : `<text x="${f(x)}" y="${f(y - box / 2 - 6)}" text-anchor="middle" font-size="${s.fs}" ${white}>${q.time}</text>`) + '</g>');
  }
  if (!phone) o.push(`<text x="${f(X(end))}" y="${f(Y(final) + (mid ? 30 : -8))}" text-anchor="end" font-size="${s.fs + 1}" font-weight="700" ${white}>${final}</text>`);
  const bad = c.subs.filter((x) => isBad(x.verdict));
  for (const r of bad) o.push(`<path d="${cross(X(r.minute), lane, 4)}" stroke="${pink}" stroke-width="2" fill="none"><title>${hm(r.minute)} ${r.letter} 被拒（${r.verdict}）</title></path>`);
  if (bad.length) {
    // 字写在叉与叉之间最宽的空当里
    const at = [0, ...bad.map((r) => r.minute), end], k = at.slice(1).reduce((a, m, i) => (m - at[i] > at[a + 1] - at[a] ? i : a), 0);
    o.push(`<text x="${f(X((at[k] + at[k + 1]) / 2))}" y="${lane + 4}" text-anchor="middle" font-size="${s.fs}" fill="${pink}">× 被拒的 ${bad.length} 发</text>`);
  }
  for (let m = 0; m <= end; m += 60) o.push(`<text x="${f(X(m))}" y="${h - 7}" text-anchor="${m === 0 ? 'start' : m === end ? 'end' : 'middle'}" font-size="${s.fs}" ${soft}>${m / 60}:00</text>`);
  return o.join('') + '</svg>';
}

/** 单场页的时间线：上面每道题一行，是谁的文件在屏幕上、每一发提交；下面是名次 */
export function lanes(c: Contest, t: Timeline, marks: Mark[], s: Size) {
  const phone = s.cls === 'phone', fs = s.fs, end = c.minutes;
  const [left, right, row] = phone ? [30, 38, 32] : s.cls === 'mid' ? [40, 140, 34] : [48, 160, 36];
  const head = 52, curve = phone ? 110 : 128, sub = 'fill="var(--color-sub)"', ink = 'var(--color-base-content)', line = 'var(--color-base-300)';
  const order = [...new Set([...c.subs.map((x) => x.letter), ...Object.keys(t.screen).filter((p) => p !== '榜')])];
  let y = head;
  const tops = [...order, ...(t.screen['榜'] ? ['榜'] : [])].map((p) => {
    const who = Object.entries(t.screen[p] ?? {}), h = p === '榜' ? 24 : who.length > 1 ? row + 12 : row;
    y += h;
    return { p, who, top: y - h, h };
  });
  const bottom = y, c0 = bottom + 42, c1 = c0 + curve, H = c1 + 34;
  const b = c.boards[0], { lines, lo, hi } = axis(t.rank, b), final = t.rank[t.rank.length - 1][1];
  const X = (m: number) => left + (m / end) * (s.w - left - right), Y = (r: number) => c0 + ((r - lo) / (hi + 2 - lo)) * (c1 - c0);
  const o = [open(s, H, `${c.name}这一场的提交、上屏时间和折合名次`)];
  // 最长的一段没有提交
  const subs = c.subs.map((x) => x.minute), quiet = subs.slice(1).map((m, i) => [subs[i], m]).sort((p, q) => q[1] - q[0] - (p[1] - p[0]))[0];
  if (quiet && quiet[1] - quiet[0] >= 60) {
    const [p, q] = quiet, text = `${Math.round(q - p)} 分钟没有提交`;
    // 字写在编号的竖线之间最宽的空当里
    const walls = [p, ...marks.map((m) => m.minute).filter((m) => m > p && m < q), q];
    const at = walls.slice(1).map((m, i) => [walls[i], m]).sort((a, b) => b[1] - b[0] - (a[1] - a[0]))[0];
    o.push(`<rect x="${f(X(p))}" y="${head - 4}" width="${f(X(q) - X(p))}" height="${bottom - head + 4}" fill="var(--color-base-200)"/>`);
    o.push(`<text x="${f(X((at[0] + at[1]) / 2))}" y="${head - 12}" text-anchor="middle" font-size="${phone ? fs : fs + 1}" font-weight="700" fill="${ink}">${s.cls === 'wide' ? `${hm(p)} 到 ${hm(q)}，` : ''}${text}</text>`);
  }
  for (let m = 0; m <= end; m += 60) {
    const x = f(X(m));
    o.push(`<path d="M${x} ${head - 4}V${bottom}M${x} ${c0}V${c1}" stroke="${line}"/><text x="${x}" y="${H - 6}" text-anchor="middle" font-size="${fs}" ${sub}>${m / 60}:00</text>`);
  }
  for (const { p, who, top, h } of tops) {
    const q = c.cells.find((x) => x.letter === p), two = who.length > 1, cy = top + h / 2;
    o.push(`<line x1="${phone ? 0 : left}" x2="${s.w - right}" y1="${top + h}" y2="${top + h}" stroke="#e6eaef"/>`);
    if (q) {
      const ok = q.state === 'ok', tone = `var(--color-${ok ? 'success' : q.state === 'bad' ? 'error' : 'sub'})`;
      o.push(`<rect x=".75" y="${cy - 11}" width="22" height="22" rx="4" fill="${ok ? tone : '#fff'}" stroke="${tone}" stroke-width="1.5"/><text x="11.75" y="${cy + 4.5}" text-anchor="middle" font-size="13" font-weight="700" fill="${ok ? '#fff' : tone}">${p}</text>`);
      if (!phone) o.push(`<text x="${s.w - right + 14}" y="${cy + 4.5}" font-size="${fs}" ${sub}>${ok ? `${q.time} ${q.by}` : q.rejected ? `没过，被拒 ${q.rejected} 发` : '没交'}</text>`);
    } else o.push(`<text x="0" y="${cy + 4.5}" font-size="${fs}" ${sub}>看榜</text>`);
    const bh = q ? (two ? 9 : 10) : 8;
    who.forEach(([m, segs], i) => {
      const yy = two ? top + 9 + i * 18 : cy - bh / 2;
      const d = segs.map(([x1, x2]) => { const w = f(Math.max(0.8, X(x2) - X(x1))); return `M${f(X(x1))} ${f(yy)}h${w}v${bh}h${-w}z`; }).join('');
      o.push(`<path d="${d}" fill="${m ? color(m) : '#a3abb8'}" fill-opacity="${m ? 0.5 : 0.7}"><title>${m ? `${m} 的文件在屏幕上` : '在看榜或题目列表'}</title></path>`);
    });
    for (const x of c.subs.filter((z) => z.letter === p)) {
      const px = X(x.minute), yy = two ? top + 13.5 : cy;
      const title = `<title>第 ${x.no} 发，${hm(x.minute)}，${x.by || '不知道谁写的'}，${x.verdict}${x.test ? `，错在测试点 ${x.test}` : ''}</title>`;
      if (x.verdict === 'AC') o.push(`<circle cx="${f(px)}" cy="${f(yy)}" r="${phone ? 5.5 : 7}" fill="var(--color-success)" stroke="#fff" stroke-width="2">${title}</circle>`);
      else {
        const d = cross(px, yy, phone ? 3.6 : 4.6);
        o.push(`<path d="${d}" stroke="#fff" stroke-width="5" fill="none"/><path d="${d}" stroke="var(--color-error)" stroke-width="2.4" fill="none">${title}</path>`);
      }
    }
  }
  // 录屏里的时刻。编号能点，挨得太近就分两行，再近就往右让
  const r = phone ? 8 : 9, step = 2 * r + 1, seat = [-99, -99];
  for (const m of marks) {
    const x = X(m.minute), k = x - seat[0] >= step ? 0 : x - seat[1] >= step ? 1 : seat[0] <= seat[1] ? 0 : 1;
    const cx = Math.max(x, seat[k] + step), cy = 11 + k * 19, tone = m.good ? 'var(--color-success)' : ink;
    seat[k] = cx;
    o.push(`<path d="M${f(x)} ${bottom}V${cy + r + 2}L${f(cx)} ${cy + r}" stroke="${tone}" stroke-opacity=".38" fill="none"/>`);
    o.push(`<a href="#p${m.no}" aria-label="看录屏里的第 ${m.no} 个时刻"><title>${m.time}　${esc(m.name)}</title><circle cx="${f(cx)}" cy="${cy}" r="${r}" fill="${tone}"/><text x="${f(cx)}" y="${cy + 4}" text-anchor="middle" font-size="${phone ? 10.5 : 11.5}" font-weight="700" fill="#fff">${m.no}</text></a>`);
  }
  // 名次
  o.push(`<text x="${phone ? 0 : left}" y="${c0 - 12}" font-size="${fs}" ${sub}>折合${short(b)}的名次，越高越好</text>`);
  for (const m of lines) {
    o.push(`<line x1="${f(X(0))}" x2="${f(X(end))}" y1="${f(Y(m.r))}" y2="${f(Y(m.r))}" stroke="#8b95a3" stroke-width="1.2" stroke-dasharray="6 4"/>`);
    o.push(`<text x="${s.w - right + (phone ? 5 : 14)}" y="${f(Y(m.r) + (phone ? 2 : 4))}" font-size="${fs}" ${sub}>${m.name} ${m.r}</text>`);
  }
  o.push(`<path d="${steps(t.rank, X, Y, end)}" fill="none" stroke="var(--color-primary)" stroke-width="2.2" stroke-linejoin="round"/>`);
  const dots = [...(phone ? [] : [t.rank[0]]), ...turns(t.rank, b.teams * 0.07)];
  dots.forEach(([m, v], i) => {
    const first = !phone && i === 0, low = v > rankAt(t.rank, Math.min(end, m + 12)) || v >= Math.max(...dots.map((d) => d[1]));
    const [dx, dy, anchor] = first ? [-8, 4.5, 'end'] : [0, low ? 16 : -10, m > end * 0.9 && phone ? 'end' : 'middle'];
    o.push(`<circle cx="${f(X(m))}" cy="${f(Y(v))}" r="3.5" fill="var(--color-primary)"/><text x="${f(X(m) + dx)}" y="${f(Y(v) + dy)}" text-anchor="${anchor}" font-size="${fs}" font-weight="700" fill="${ink}">${v}</text>`);
  });
  o.push(`<text x="${s.w - right + (phone ? 5 : 14)}" y="${f(Y(final) + 8)}" font-size="${fs}" font-weight="700" fill="${ink}">${phone ? '' : '终场 '}${final}</text>`);
  return o.join('') + '</svg>';
}

/** 估一段字有多宽 */
const wide = (text: string, fs: number) => [...text].reduce((a, c) => a + (c.charCodeAt(0) > 255 ? 1 : c === ' ' ? 0.3 : 0.6), 0) * fs;

/** 名次的标尺：实际名次和“只改一项”以后的名次。第一个点是实际名次，标签自己找不撞的位置 */
export function ruler(pts: { name: string; rank: number }[], b: Board, s: Size) {
  const phone = s.cls === 'phone', fs = s.fs, bar = 16, row = fs + 11, now = pts[0].rank, medals = b.medals ?? [];
  const X = (r: number) => ((r - 1) / (b.teams - 1)) * s.w;
  const labels = pts.map((p, i) => {
    const text = `${p.name}${i ? '，' : ''}第 ${p.rank}`, size = i ? fs : fs + 1;
    return { text, size, main: !i, rank: p.rank, x: X(p.rank), tw: wide(text, size) + 10 };
  });
  type Place = { k: number; up: number; a: number; b: number; x: number; cost: number };
  const places = labels.map((l) =>
    [0, 1, 2].flatMap((k) =>
      (l.main ? [1] : [1, -1]).flatMap((up) =>
        [0, 0.5, 1].map((at): Place => {
          const a = Math.min(Math.max(l.x + 2 - (l.tw - 4) * at - (at === 0 ? 4 : 0), 0), s.w - l.tw);
          const side = l.main || l.rank < now - 9 ? 1 : -1, best = l.main || l.rank > now ? 0 : l.rank < now - 9 ? 0.5 : 1;
          return { k, up, a, b: a + l.tw, x: l.x, cost: k * 4 + (up === side ? 0 : 2) + Math.abs(at - best) };
        }),
      ),
    ),
  );
  const clash = (p: Place, q: Place) =>
    p.up === q.up && (p.k === q.k ? p.a < q.b && q.a < p.b : p.k > q.k ? p.x > q.a - 2 && p.x < q.b : q.x > p.a - 2 && q.x < p.b);
  let best: { cost: number; done: Place[] } = { cost: Infinity, done: [] };
  // 点很少，所有摆法都试一遍，取最省行数的
  const pick = (i: number, done: Place[], cost: number) => {
    if (cost >= best.cost) return;
    if (i === labels.length) best = { cost, done };
    else for (const p of places[i]) if (!done.some((q) => clash(p, q))) pick(i + 1, [...done, p], cost + p.cost);
  };
  pick(0, [], 0);
  const put = best.done.map((p, i) => ({ ...labels[i], ...p })), rows = (up: number) => Math.max(0, ...put.filter((q) => q.up === up).map((q) => q.k + 1));
  const y = rows(1) * row + 20, H = y + bar + rows(-1) * row + 10;
  const o = [open(s, H, `${b.name} ${b.teams} 队里的位置：${put.map((q) => q.text).join('，')}`)];
  const edge = [1, ...medals, b.teams];
  edge.slice(1).forEach((to, i) => {
    const from = edge[i], tone = medals[i] ? ['#e9c766', '#c3cbd6', '#dfb490'][i] : '#eef1f5';
    o.push(`<rect x="${f(X(from) + (i ? 1 : 0))}" y="${y}" width="${f(X(to) - X(from) - 1)}" height="${bar}" fill="${tone}"/>`);
    if (medals[i]) o.push(`<text x="${f((X(from) + X(to)) / 2)}" y="${y + 12.5}" text-anchor="middle" font-size="12" fill="var(--color-base-content)">${'金银铜'[i]}${phone && !i ? '' : ` ${medals[i]}`}</text>`);
  });
  for (const q of put) {
    const y1 = q.up > 0 ? y - 2 : y + bar + 2, y2 = q.up > 0 ? y - 12 - q.k * row : y + bar + 12 + q.k * row;
    o.push(`<line x1="${f(q.x)}" x2="${f(q.x)}" y1="${y1}" y2="${f(y2)}" stroke="var(--color-${q.main ? 'primary' : 'sub'})" stroke-width="${q.main ? 2.5 : 1.2}"/>`);
    o.push(`<text x="${f((q.a + q.b) / 2)}" y="${f(q.up > 0 ? y2 - 5 : y2 + fs)}" text-anchor="middle" font-size="${q.size}" font-weight="${q.main ? 700 : 400}" fill="var(--color-${q.main ? 'primary' : 'base-content'})">${esc(q.text)}</text>`);
  }
  return o.join('') + '</svg>';
}

/** 每场被拒几发的小柱子，放在蓝底上 */
export function spark(rows: { day: string; n: number }[]) {
  const h = 40, gap = 28, w = rows.length * gap, max = Math.max(1, ...rows.map((r) => r.n));
  const o = [`<svg viewBox="0 0 ${w} ${h + 16}" width="${w}" height="${h + 16}" role="img" aria-label="每场被拒：${rows.map((r) => `${r.day} ${r.n} 发`).join('，')}">`];
  rows.forEach((r, i) => {
    const bh = (r.n / max) * (h - 14), x = i * gap;
    o.push(`<rect x="${x}" y="${f(h - bh)}" width="20" height="${f(Math.max(1, bh))}" fill="#fff" fill-opacity="${i === rows.length - 1 ? 1 : 0.55}"/><text x="${x + 10}" y="${f(h - bh - 4)}" text-anchor="middle" font-size="12" fill="#fff">${r.n}</text>`);
  });
  o.push(`<text x="0" y="${h + 14}" font-size="12" fill="var(--color-on-band)">${rows[0].day}</text><text x="${w - 8}" y="${h + 14}" text-anchor="end" font-size="12" fill="var(--color-on-band)">${rows[rows.length - 1].day}</text>`);
  return o.join('') + '</svg>';
}
