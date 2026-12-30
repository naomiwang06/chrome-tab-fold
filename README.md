# 分頁折疊（chrome-tab-fold）

給「Chrome 分頁開幾百個、捨不得關」的人用的 Claude skill。Windows 和 Mac 都能用。

作者：Naomi（IG @naomi.do.write）

跟 Claude 說「幫我折疊分頁」，它會：

1. 先問你哪些視窗不要動（例如工作用的）
2. 列出分頁，分好類，做成一頁：每一類可以點開、收合，也能搜尋、標 ✓ 留著 / ✕ 不要，另附 Chrome 書籤匯入檔
3. 分析你為什麼一直開爆、又開了哪些重複，給幾個具體建議
4. 你確認都有收進去，才關分頁

下次再折疊時，會把上一版收藏頁併進來，以前收的不會不見。

## 需要

- Google Chrome
- Claude 桌面版的「Code」分頁，或 Claude Code（需要付費方案；一般聊天視窗不能用）
- Windows 如果沒有 Python，Claude 會先問你要不要裝

## Windows 和 Mac 差在哪

- **Windows**：在要整理的視窗按 `Ctrl+Shift+D`，把分頁全部存成書籤，資料夾取名「大掃除」，剩下的交給 Claude。Claude 沒辦法幫你關分頁，最後自己關：在收藏頁的分頁上按右鍵 →「關閉其他分頁」，一次關完。
- **Mac**：Claude 直接讀分頁，你同意後也能幫你關。第一次會問要不要允許控制 Chrome，按允許。

## 安裝

打開 Claude 桌面版的「Code」分頁，貼上這句：

```
幫我安裝這個 skill：https://github.com/naomiwang06/chrome-tab-fold
```

或下載 [skill 的 zip 檔](https://github.com/naomiwang06/chrome-tab-fold/archive/refs/heads/main.zip)，把 zip 交給 Claude，說「幫我安裝這個 skill」。

想自己放的話，解壓縮後把資料夾名稱從 `chrome-tab-fold-main` 改成 `chrome-tab-fold`，再放到：

- Windows：`C:\Users\你的名字\.claude\skills\`
- Mac：`~/.claude/skills/`

## 隱私

程式在你自己的電腦上跑，產生的頁面是本機檔案，不會放到網路上。

不過 Claude 要幫你分類，所以會讀到分頁的標題和網址。先把銀行、公司後台、私人文件的分頁關掉再開始。

## 小提醒

- 關分頁前，看一下有沒有打到一半還沒存的文字。
- Chrome 開到卡住時，先等它恢復再整理，不要強制結束。
