#!/bin/sh
# 把 playbook/after-vp.md 和 playbook/after-vp/ 下的学习单排成一份 PDF。
# 用法：sh playbook/after-vp/pdf/build.sh <日期> <输出.pdf>
# 例子：sh playbook/after-vp/pdf/build.sh 2026-12-29 "playbook/after-vp/2026-12-29_六场VP_赛后要学会什么.pdf"
# 需要 pandoc、XeLaTeX 和 Noto CJK SC 字体。中间文件写在临时目录，不留在仓库里。
set -eu

[ $# -eq 2 ] || { echo "用法：sh $0 <日期> <输出.pdf>" >&2; exit 2; }
date=$1
out=$2
here=$(cd "$(dirname "$0")" && pwd)
src=$(dirname "$here")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# 中文的副标题写进文件再交给 pandoc，不走命令行参数，免得受终端编码影响。
count=$(ls "$src"/[0-9]*.md | wc -l | tr -d ' ')
cat >"$tmp/meta.yaml" <<META
date: "$date"
subtitle: "总览和 $count 场的学习单　·　$date"
META
pandoc "$src/../after-vp.md" "$src"/[0-9]*.md \
  --from gfm --to latex-smart --standalone --no-highlight \
  --lua-filter "$here/filter.lua" --template "$here/template.tex" \
  --metadata-file "$tmp/meta.yaml" \
  --output "$tmp/after-vp.tex"

for pass in 1 2; do
  xelatex -no-shell-escape -interaction=nonstopmode -halt-on-error \
    -output-directory "$tmp" "$tmp/after-vp.tex" >"$tmp/xelatex.log" || {
      tail -n 30 "$tmp/xelatex.log" >&2; exit 1; }
done
if grep -q 'Missing character' "$tmp/after-vp.log"; then
  echo "有字体缺字：" >&2
  grep 'Missing character' "$tmp/after-vp.log" | sort -u >&2
  exit 1
fi
# 每张学习单不超过两页，正反一张 A4。超了只提醒，由人决定删哪几行。
awk -F'[}][{]' '
  /^\\newlabel\{card-/ { sub(/^\\newlabel\{card-/, "", $1); name[++n] = $1; page[n] = $3 }
  /^\\newlabel\{doc-end\}/ { last = $3 }
  END {
    page[n + 1] = last + 1
    for (i = 1; i <= n; i++) {
      if (page[i + 1] - page[i] > 2) {
        printf "提醒：%s 的学习单排了 %d 页，超过两页。\n", name[i], page[i + 1] - page[i]
      }
    }
  }
' "$tmp/after-vp.aux" >&2
cp "$tmp/after-vp.pdf" "$out"
echo "已生成 $out"
