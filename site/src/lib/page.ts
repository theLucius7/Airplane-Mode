// 页面上的小动作。不开脚本也能读全部内容。
const root = document.documentElement;
document.querySelector('.theme')?.addEventListener('click', () => {
  const dark = root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme = dark ? 'light' : 'dark';
  try {
    localStorage.setItem('theme', root.dataset.theme);
  } catch {}
});

// 屏幕窄时导航放不下，把现在这一栏挪出来
const nav = document.querySelector<HTMLElement>('.top nav');
const here = nav?.querySelector<HTMLElement>('a[aria-current]');
if (nav && here) nav.scrollLeft = here.offsetLeft - nav.offsetLeft - (nav.clientWidth - here.offsetWidth) / 2;

// 图上的提示：鼠标、键盘、手指都能看到
const tip = document.createElement('div');
tip.className = 'tip';
document.body.append(tip);
const show = (el: HTMLElement) => {
  tip.textContent = el.dataset.tip!;
  const a = el.getBoundingClientRect(),
    b = tip.getBoundingClientRect();
  tip.style.left = Math.min(Math.max(8, a.left + a.width / 2 - b.width / 2), innerWidth - b.width - 8) + 'px';
  tip.style.top = (a.top - b.height - 8 < 8 ? a.bottom + 8 : a.top - b.height - 8) + 'px';
  tip.classList.add('on');
};
const hide = () => tip.classList.remove('on');
for (const type of ['pointerover', 'focusin', 'pointerdown'] as const)
  addEventListener(type, (e) => {
    const el = e.target instanceof Element && e.target.closest<HTMLElement>('[data-tip]');
    el ? show(el) : hide();
  });
addEventListener('scroll', hide, { passive: true, capture: true });

addEventListener('click', async (e) => {
  const at = e.target as Element;
  // 剧透：点一下才看得清
  at.closest('.veil')?.classList.toggle('open');
  // 点到导出菜单外面就收起来
  for (const d of document.querySelectorAll<HTMLDetailsElement>('.export[open]')) if (!d.contains(at)) d.open = false;
  // 复制。浏览器不让写剪贴板的话，把文字摆出来自己选
  const b = at.closest<HTMLElement>('[data-copy]');
  if (!b) return;
  const say = b.querySelector('small')!,
    was = (b.dataset.was ??= say.textContent!);
  try {
    await navigator.clipboard.writeText(b.dataset.copy!);
    say.textContent = '复制好了';
  } catch {
    say.textContent = '浏览器不让复制，选中下面的文字';
    const box = b.parentElement!;
    const t = box.querySelector('textarea') ?? box.appendChild(document.createElement('textarea'));
    t.readOnly = true;
    t.value = b.dataset.copy!;
    t.select();
  }
  setTimeout(() => (say.textContent = was), 4000);
});

// 筛选：几个条件同时满足的行才显示
for (const form of document.querySelectorAll<HTMLFormElement>('[data-filter]')) {
  const list = document.getElementById(form.dataset.filter!)!;
  const rows = [...list.querySelectorAll<HTMLElement>('[data-row]')],
    out = form.querySelector('output');
  const run = () => {
    const want = new FormData(form),
      who = want.get('who'),
      tier = want.get('tier'),
      topic = want.get('topic');
    for (const r of rows)
      r.hidden =
        (!!who && !r.dataset.who!.split(' ').includes(String(who))) ||
        (!!tier && r.dataset.tier !== tier) ||
        (!!topic && r.dataset.topic !== topic);
    if (out) out.textContent = `${rows.filter((r) => !r.hidden).length} 道`;
  };
  form.addEventListener('change', () => {
    list.classList.add('open');
    run();
  });
  form.querySelector('button.all')?.addEventListener('click', () => list.classList.add('open'));
  run();
}
