// Markdown 写错多半不报错，只是悄悄排错或丢字。这里把碰到过的几种查出来，查到就停，不发布。
const BOX = { NOTE: '说明', TIP: '提示', IMPORTANT: '要紧', WARNING: '小心', CAUTION: '别这样做' };
const count = (s, pattern) => (s.match(pattern) ?? []).length;

export const strict = () => (tree, file) => {
  const src = String(file);
  const from = (n) => n.position?.start.offset ?? 0;
  const to = (n) => n.position?.end.offset ?? 0;
  let open = 0,
    last;

  const visit = (n) => {
    // > [!NOTE] 变成提示框
    if (n.type === 'blockquote') {
      const t = n.children[0]?.children?.[0];
      const m = t?.type === 'text' && t.value.match(/^\[!(\w+)\][ \t]*(\n|$)/);
      if (m) {
        if (!BOX[m[1]]) file.fail(`没有 [!${m[1]}] 这种提示框，只有 ${Object.keys(BOX).join('、')}`, n);
        t.value = t.value.slice(m[0].length);
        if (!t.value && n.children[0].children.length === 1) n.children.shift();
        const hProperties = { className: [m[1].toLowerCase()], 'aria-label': BOX[m[1]] };
        n.data = { hName: 'aside', hProperties };
      }
    }
    if (n.type === 'text' && n.value.includes('**')) file.fail('这里的 ** 没有变成加粗，检查有没有配对', n);
    if (n.type === 'delete' && !src.startsWith('~~', from(n)))
      file.fail('两个 ~ 之间的字会被划掉，范围写成“到”或 –', n);
    if (n.type === 'emphasis' && /[\w)]/.test(src[from(n) - 1] ?? '') && /[\w(]/.test(src[to(n)] ?? ''))
      file.fail('乘号写成 * 会变成斜体，放进公式或代码里', n);
    if (n.type === 'list' && n.ordered && n.start >= 100) file.fail(`行首的“${n.start}.”变成了列表编号`, n);
    if (n.type === 'table') {
      const head = n.children[0].children.length;
      for (const row of n.children)
        if (row.children.length !== head)
          file.fail(`这一行 ${row.children.length} 格，表头 ${head} 格，多半是格子里的 | 没写成 \\|`, row);
    }
    if (n.type === 'html') {
      open += count(n.value, /<details\b/g) - count(n.value, /<\/details>/g);
      last = n;
    }
    // 一行写完的 $$…$$ 也当成单独一行的公式
    if (n.type === 'inlineMath' && src.startsWith('$$', from(n)))
      n.data.hProperties = { className: ['language-math', 'math-display'] };
    n.children?.forEach(visit);
  };
  visit(tree);
  if (open) file.fail('<details> 和 </details> 没有配对', last);
};
