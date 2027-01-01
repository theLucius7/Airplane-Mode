// 仓库里的相对链接改成网页地址：页面指到页面，其余文件指到 GitHub。指向不存在的文件就停。
import { existsSync, statSync } from 'node:fs';
import { dirname, join, posix, relative, sep } from 'node:path';
import { BASE, GITHUB, page, ROOT } from './paths.mjs';

export const links = () => (tree, file) => {
  const here = file.path && relative(ROOT, dirname(file.path)).split(sep).join('/');
  const visit = (node) => {
    if (node.type === 'link' && !/^([a-z]+:|#|\/)/i.test(node.url)) {
      const [path, hash] = decodeURI(node.url).split('#');
      const at = posix.join(here ?? '', path);
      const full = join(ROOT, at);
      if (here === undefined || !existsSync(full)) file.fail(`链接指向不存在的文件：${node.url}`, node);
      const folder = statSync(full).isDirectory();
      const index = folder && existsSync(join(full, 'README.md'));
      const to = page(index ? posix.join(at, 'README.md') : at);
      node.url = to
        ? BASE + to + (hash ? `#${hash}` : '')
        : `${GITHUB}/${folder ? 'tree' : 'blob'}/main/${encodeURI(at)}`;
    }
    node.children?.forEach(visit);
  };
  visit(tree);
};
