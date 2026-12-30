#!/bin/bash
# 關閉清單裡的分頁（限 Mac）。清單每行：視窗id<Tab>分頁id；只有視窗id 一欄代表關整個視窗。
# Chrome 的視窗和分頁 id 是「文字」，所以一律用文字比對。
# Chrome 關分頁是非同步的，會重複確認到清單裡的都不在為止（最多 6 輪）。
LIST="$1"; [ -f "$LIST" ] || { echo "用法：close_tabs.sh 清單.tsv"; exit 1; }
LIST="$(cd "$(dirname "$LIST")" && pwd)/$(basename "$LIST")"
for round in 1 2 3 4 5 6; do
  left=$(osascript - "$LIST" <<'AS'
on run argv
  set lines_ to paragraphs of (read (POSIX file (item 1 of argv)) as «class utf8»)
  set found_ to 0
  with timeout of 120 seconds
    tell application "Google Chrome"
      repeat with wi from (count of windows) to 1 by -1
        set w to window wi
        set wid to (id of w) as text
        if lines_ contains wid or lines_ contains (wid & (ASCII character 9)) then
          set found_ to found_ + 1
          close w
        else
          repeat with ti from (count of tabs of w) to 1 by -1
            set tid to (id of tab ti of w) as text
            if lines_ contains (wid & (ASCII character 9) & tid) then
              set found_ to found_ + 1
              close tab ti of w
            end if
          end repeat
        end if
      end repeat
    end tell
  end timeout
  return found_
end run
AS
)
  [ -n "$left" ] || { echo "Chrome 沒有回應，先停下來，不要強制結束 Chrome"; exit 1; }
  echo "第 $round 輪：清單裡還有 $left 個開著，已送出關閉"
  [ "$left" = "0" ] && { [ "$round" = 1 ] && { echo "一個都沒找到，清單可能過期了，請重新列出分頁"; exit 1; }; echo "完成"; exit 0; }
  sleep 2
done
echo "跑完 6 輪仍有分頁沒關，請手動檢查"; exit 1
