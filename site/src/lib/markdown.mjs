// Markdown 的规则，正文和表里的短句用同一套：GitHub 的写法，加 $公式$、<details> 折叠、> [!NOTE] 提示框。
import rehypeKatex from 'rehype-katex';
import remarkCjkFriendly from 'remark-cjk-friendly';
import remarkMath from 'remark-math';
import { links } from './links.mjs';
import { strict } from './strict.mjs';
import { tables } from './tables.mjs';

/** rehype-katex 遇到写错的公式只留一条警告，页面上出一段红字。这里改成直接停下。 */
const badMath = () => (tree, file) => {
  for (const m of file.messages)
    if (m.source === 'rehype-katex') file.fail(`公式写错了：${m.cause?.message ?? m.reason}`, m.place);
};

export const remarkPlugins = [remarkMath, remarkCjkFriendly, strict, links];
export const rehypePlugins = [[rehypeKatex, { strict: 'ignore' }], badMath, tables];
