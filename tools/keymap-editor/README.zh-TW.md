# 本機 ZMK 編輯與 GitHub 同步

啟動：在儲存庫根目錄執行 `python3 tools/keymap-editor/server.py`（Windows 可用 `py`）。需要 Python 3、Git，以及 Chromium / Chrome / Edge。

1. 先在終端機設定 GitHub 的 Git 登入（例如 Git Credential Manager 或 `gh auth login` + `gh auth setup-git`），設定 Git user.name / user.email。程式不收集或儲存 token。
2. 在頁面下方選 **File System**，透過選檔視窗開啟這份儲存庫的 `config/cradio.keymap`。請確認選的是本次 clone 的檔案。
3. 圖形化修改後按編輯器的儲存功能，頂部「重新整理狀態」可檢查實際磁碟差異。
4. 填提交說明，按「提交配置並推送 GitHub」。僅提交 `config/`；推送到畫面所列的目前分支，不會強制覆寫遠端。
5. 由 Actions 連結查看編譯並下載韌體。是否自動編譯由儲存庫原有 workflow 的觸發條件決定；本工具不直接編譯或燒錄。

更新前必須沒有未提交內容，採 fast-forward only。若遠端領先／分岔、登入失敗，請在終端機處理後重試。不要在編輯器有未儲存內容時更新磁碟檔。

開發分支是 feature/local-keymap-editor；日常操作前可在終端機切到自己的配置分支。第一次推送會建立同名分支。本工具原始碼放在 tools/keymap-editor；本次開發完成後尚未 push。

## 第三方內容

site/ 是既有離線版中的作者已發布網頁編譯檔，不是最新版完整原始碼。作者未公開新版原始碼；本地 Git 服務與控制介面的原始碼是 server.py、dashboard.html、dashboard.js。保留 LICENSE-upstream.txt 與各編譯檔 LICENSE 註記。若需從原始碼重建第三方編輯器，必須另用作者公開的較舊 MIT 原始碼並驗證功能差異。這套工具不依賴作者的 API 伺服器。

服務只監聽本機，隨機選擇可用連接埠；不要對外公開或轉送。關閉終端機即停止。
