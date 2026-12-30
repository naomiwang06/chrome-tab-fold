#!/bin/bash
# 列出 Chrome 所有分頁：視窗id <Tab> 分頁id <Tab> 標題 <Tab> 網址
# 無痕視窗會跳過。限 Mac。
# Chrome 被系統暫停時會逾時（-1712），這時請不要強制結束 Chrome。
osascript <<'AS'
with timeout of 120 seconds
  set SEP to ASCII character 9
  set NL to ASCII character 10
  set out to ""
  tell application "Google Chrome"
    repeat with w in windows
      if mode of w is not "incognito" then
      set wid to (id of w) as text
      repeat with tb in tabs of w
        set ttl to title of tb
        set AppleScript's text item delimiters to {SEP, NL, return}
        set parts to text items of ttl
        set AppleScript's text item delimiters to " "
        set ttl to parts as text
        set AppleScript's text item delimiters to ""
        set out to out & wid & SEP & ((id of tb) as text) & SEP & ttl & SEP & (URL of tb) & NL
      end repeat
      end if
    end repeat
  end tell
  return out
end timeout
AS
