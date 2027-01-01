// Markdown 表格在手机上横着滑，不把字挤成一列一个。每列的最小宽度按这一列最长的字数定，最多 11 个字。
const text = (n) =>
  n.value ?? (n.properties?.className?.includes('katex-mathml') ? '' : (n.children ?? []).map(text).join(''));
const width = (s) => [...s.trim()].reduce((w, ch) => w + (ch.charCodeAt(0) > 0x2e7f ? 1 : 0.56), 0);
const all = (n, tag, out = []) => {
  for (const c of n.children ?? []) c.tagName === tag ? out.push(c) : all(c, tag, out);
  return out;
};

export const tables = () => (tree) => {
  for (const t of all(tree, 'table')) {
    const rows = all(t, 'tr').map((r) => r.children.filter((c) => /^t[dh]$/.test(c.tagName)));
    rows[0]?.forEach((th, i) => {
      const most = Math.min(11, Math.max(...rows.map((r) => (r[i] ? width(text(r[i])) : 0))));
      th.properties.style = `min-width:calc(${most.toFixed(1)}rem + 24px);${th.properties.style ?? ''}`;
    });
  }
};
