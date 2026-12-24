# Tampermonkey 安裝門檻

觀眾端只需要 Chrome 或 Edge + Tampermonkey，Mac／Windows 相同。

1. 安裝 Tampermonkey 擴充功能。
2. 打開 `chrome://extensions`（Edge 是 `edge://extensions`）
   → Tampermonkey「詳細資料」→ 打開「**允許使用者指令碼**」。
   Chrome 138 之後沒開這個，腳本在選單看起來已啟用、
   但不會注入頁面，字幕就是不出來——最容易卡住的一步。
   沒有這個開關的版本，開右上角「開發人員模式」。
3. 把 `.user.js` 拖進瀏覽器視窗，或點製作者給的連結，
   Tampermonkey 跳安裝頁按「安裝」；覆蓋舊版不用先刪。
4. 回 YouTube 影片頁**重新整理**（腳本在頁面載入時注入，
   裝之前開著的頁面不會生效），按播放。
5. 建議關掉 YouTube 自動 CC，避免跟掛載字幕打架；
   自動 CC 是語音辨識，選手名不可靠。

發布給別人：把 `.user.js` 放固定網址，產生時加
`mount --update-url <網址>`，metadata 會帶
`@updateURL`／`@downloadURL`，Tampermonkey 自動檢查更新。

圖文教學見專案根目錄 `tampermonkey-教學.html`。
