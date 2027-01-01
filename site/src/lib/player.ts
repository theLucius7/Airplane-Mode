// 看本机的录屏。文件名里有开录时刻（Screen Recording 2026-12-27 at 13.01.17.mov），
// 减去开赛时刻就知道赛时 0:00 在哪一秒。分成几段也认得。文件只在浏览器里打开，不上传。
type Part = { url: string; from: number; length: number };
const pad = (n: number) => String(Math.floor(n)).padStart(2, '0');
const clock = (s: number) => `${Math.floor(s / 3600)}:${pad((s / 60) % 60)}:${pad(s % 60)}`;
const seconds = (h: string, m: string, s: string) => Number(h) * 3600 + Number(m) * 60 + Number(s);

/** 文件名里日期后面的钟点。12 小时制的“1.01.17 PM”“下午1.01.17”也认 */
function began(name: string) {
  const t = name
    .replace(/\d{4}[-._]\d{2}[-._]\d{2}/, '')
    .match(/(上午|下午)?\s*(\d{1,2})[.:_-](\d{2})[.:_-](\d{2})\s*([AP]M)?/i);
  if (!t) return null;
  const late = /下午|p/i.test(`${t[1]}${t[5]}`) && Number(t[2]) < 12;
  return seconds(t[2], t[3], t[4]) + (late ? 12 * 3600 : 0);
}

for (const box of document.querySelectorAll<HTMLElement>('.watch[data-start]')) {
  const [h, m, s] = box.dataset.start!.split(':'),
    start = seconds(h, m, s);
  const video = box.querySelector('video')!,
    now = box.querySelector<HTMLElement>('.now')!;
  const input = box.querySelector<HTMLInputElement>('input[type=file]')!;
  let parts: Part[] = [],
    open: Part | null = null,
    want = 0;

  /** 跳到赛时 at 的前 5 秒 */
  const go = (at: number) => {
    want = at;
    for (const li of box.querySelectorAll('li'))
      li.classList.toggle('on', Number(li.querySelector<HTMLElement>('[data-at]')?.dataset.at) === at);
    if (!parts.length) return input.click();
    const part = parts.findLast((x) => x.from <= at) ?? parts[0];
    if (at > part.from + part.length) {
      now.textContent = `赛时 ${clock(at)} 没有录到`;
      return;
    }
    const seek = () => {
      video.currentTime = Math.max(0, at - part.from - 5);
      video.play().catch(() => {});
    };
    if (part === open) return seek();
    open = part;
    video.hidden = false;
    video.src = part.url;
    video.addEventListener('loadedmetadata', seek, { once: true });
  };

  const load = (f: File) =>
    new Promise<Part | string>((ok) => {
      const at = began(f.name),
        v = document.createElement('video');
      if (at === null) return ok(`${f.name} 的文件名里没有开录时刻，对不上赛时`);
      const url = URL.createObjectURL(f);
      v.preload = 'metadata';
      v.src = url;
      v.onloadedmetadata = () => ok({ url, from: at - start, length: v.duration });
      v.onerror = () => ok('这个浏览器放不了这份录屏的编码，换 Safari 或 Chrome 再试');
    });

  input.addEventListener('change', async () => {
    const got = await Promise.all([...(input.files ?? [])].map(load));
    parts.forEach((x) => URL.revokeObjectURL(x.url));
    parts = got.filter((x) => typeof x !== 'string').sort((a, b) => a.from - b.from);
    open = null;
    if (!parts.length) {
      now.textContent = got.find((x) => typeof x === 'string') ?? '';
      return;
    }
    box.classList.add('ready');
    go(want);
  });
  video.addEventListener('timeupdate', () => {
    const at = open ? video.currentTime + open.from : 0;
    now.textContent = at < 0 ? '还没开赛' : `赛时 ${clock(at)}`;
  });
  box.addEventListener('click', (e) => {
    const b = (e.target as Element).closest<HTMLElement>('[data-at]');
    if (b) go(Number(b.dataset.at));
  });
}
