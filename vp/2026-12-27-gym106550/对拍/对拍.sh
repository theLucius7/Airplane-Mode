#!/bin/bash
# 通用对拍。用法：bash 对拍.sh "<生成数据的命令>" <自己的程序> <暴力> [份数，默认 1000]
# 生成数据的命令里写 SEED 的地方会依次换成 1, 2, 3, ...；没写 SEED 就接在命令最后。例子见 说明.md
if [ $# -lt 3 ]; then echo '用法：bash 对拍.sh "<生成数据的命令>" <自己的程序> <暴力> [份数]'; exit 2; fi
gen="$1"; sol="$2"; brute="$3"; cnt="${4:-1000}"
tmp=$(mktemp -d)
for ((i = 1; i <= cnt; i++)); do
    if [[ "$gen" == *SEED* ]]; then cmd="${gen//SEED/$i}"; else cmd="$gen $i"; fi
    $cmd > "$tmp/in.txt"
    if ! "$sol" < "$tmp/in.txt" > "$tmp/out1.txt"; then
        echo "第 $i 份数据：自己的程序异常退出。输入存在 $tmp/in.txt（生成命令：$cmd）"
        exit 1
    fi
    "$brute" < "$tmp/in.txt" > "$tmp/out2.txt"
    if ! cmp -s "$tmp/out1.txt" "$tmp/out2.txt"; then
        echo "第 $i 份数据不一样。输入存在 $tmp/in.txt（生成命令：$cmd）"
        # 逐行比，列出前 5 处不同
        awk 'NR == FNR { a[FNR] = $0; n = FNR; next }
             a[FNR] != $0 { print "  输出的第 " FNR " 行：自己的程序是 [" a[FNR] "]，暴力是 [" $0 "]"; if (++c == 5) exit }
             END { if (c < 5 && n > FNR) print "  自己的程序多输出了 " n - FNR " 行" }' "$tmp/out1.txt" "$tmp/out2.txt"
        exit 1
    fi
done
echo "$cnt 份全部一致"
rm -rf "$tmp"
