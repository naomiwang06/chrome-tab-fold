#!/bin/bash
# 把每個 Chrome 帳號的 Sessions 資料夾複製一份備份（只複製，不改原檔）
C="$HOME/Library/Application Support/Google/Chrome"
STAMP=$(date +%Y%m%d-%H%M)
n=0
for p in "$C"/Default "$C"/Profile*; do
  [ -d "$p/Sessions" ] || continue
  cp -Rp "$p/Sessions" "$p/Sessions-備份-$STAMP" && n=$((n+1))
  echo "已備份：$(basename "$p")/Sessions-備份-$STAMP"
done
echo "共備份 $n 個帳號"
