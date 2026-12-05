# 本機 ZMK Keymap Editor 使用與疑難排解

本工具在本機瀏覽器編輯 ZMK 按鍵配置，透過本機 Git 提交並推送到 GitHub。編輯器不要求輸入或保存 GitHub Token；登入由本機 Git 憑證工具處理。

## 1. 下載與啟動

需要 Python 3、Git，以及支援 File System Access API 的瀏覽器。建議 Google Chrome 或 Edge；Brave 請先完成下方設定。

```bash
git clone --branch feature/local-keymap-editor https://github.com/kibymo/zmk-config.git zmk-config-editor
cd zmk-config-editor
python3 tools/keymap-editor/server.py
```

Windows 可使用 `py tools/keymap-editor/server.py`。

保留這個終端機視窗，開啟程式當次印出的 `http://127.0.0.1:…` 網址。連接埠每次可能不同，請以當次輸出為準。服務只供本機使用，不要對外轉送；按 Ctrl+C 停止。

## 2. 第一次設定 GitHub 登入（建議方式）

使用 GitHub CLI 保存登入，避免每次推送都要輸入 Token。

Manjaro 若尚未安裝：

```bash
sudo pacman -S github-cli
```

接著在專案目錄執行：

```bash
gh auth login --hostname github.com --git-protocol https --web
```

終端機會顯示一次性驗證碼，例如 `XXXX-XXXX`。在開啟的 GitHub「Authorize your device」頁面輸入這組碼，按 Continue，再完成授權。這組碼來自你自己正在執行的登入指令，不是 GitHub 密碼，也不是 PAT。

登入完成後：

```bash
gh auth setup-git --hostname github.com
gh auth status
GIT_TERMINAL_PROMPT=0 git push --dry-run origin HEAD
```

最後一行是測試，不會真的推送修改。若成功且不詢問帳密，編輯器便能使用背景 Git 操作。

GitHub CLI 會優先使用系統憑證儲存區；若系統沒有可用的憑證儲存區，可能退回設定檔保存。以 `gh auth status` 顯示的位置為準，不要貼出憑證檔或 Token。登入不是永久保證：憑證過期、撤銷或帳號授權變更後，需要重新登入。

若提交時提示缺少作者身分，在此專案設定：

```bash
git config --local user.name "你的提交顯示名稱"
git config --local user.email "你的 GitHub 提交信箱"
```

提交作者名稱／信箱與 GitHub 登入憑證是不同設定。

## 3. Brave 看不到 File System

Brave 雖然使用 Chromium，仍可能預設停用 File System Access API；使用者代理字串含 Chrome 不代表實際瀏覽器就是 Google Chrome。

1. 在 Brave 網址列輸入 `brave://flags/#file-system-access-api`。
2. 將 File System Access API 設為 Enabled。
3. 按 Relaunch 重新啟動瀏覽器。
4. 保持 Python 服務執行，重新開啟當次印出的本機網址。
5. 在編輯器來源選單選 File System，再使用 Import Keymaps 開啟檔案。

旗標名稱與可用性可能隨 Brave 版本改變；若找不到，改用 Google Chrome 或 Edge。

如仍未出現，可在編輯器頁面的開發者工具 Console 檢查：

```js
[window.isSecureContext, typeof window.showOpenFilePicker]
```

預期為 `[true, "function"]`。若為 `[true, "undefined"]`，代表目前頁面沒有這項 API；先處理瀏覽器功能，再重試。請從 Python 提供的 loopback 網址開啟，不要直接雙擊 HTML。

## 4. 日常操作

1. 啟動 `python3 tools/keymap-editor/server.py`。
2. 在下方編輯器選 File System → Import Keymaps。
3. 選擇「這份 clone」中的 `config/cradio.keymap`，避免誤開另一份副本。
4. 修改按鍵，使用編輯器的儲存功能寫回檔案；若瀏覽器詢問檔案寫入權限，允許本次選取的檔案。
5. 按頂部「重新整理狀態」，檢查磁碟上的配置差異。
6. 填寫提交說明，按「提交配置並推送 GitHub」。
7. 檢查 GitHub 上的提交；如要取得韌體，再查看 Actions 是否觸發編譯。

工具僅提交 `config/`，推送到畫面顯示的目前分支。是否執行韌體編譯取決於既有 workflow 的分支與觸發條件；推送成功不等於編譯成功。本工具不直接編譯或燒錄。

更新功能要求工作目錄乾淨，採 fast-forward only。不要在編輯器尚有未儲存修改時更新磁碟上的檔案。遠端領先、分支分岔或暫存區含非 config 檔案時，先在終端機檢查，不要強制推送。

## 5. 曾遇到的問題

### Git 操作失敗，但沒有詳細原因

目前介面會將 Git 失敗顯示成通用訊息，因此這段提示本身不能判斷根因。在專案目錄檢查：

```bash
git status -sb
git var GIT_AUTHOR_IDENT
git fetch origin
GIT_TERMINAL_PROMPT=0 git push --dry-run origin HEAD
```

先處理終端機指出的登入、作者身分或分支問題，再回介面操作。

### 終端機輸入 Token 可以成功，編輯器仍失敗

編輯器以 `GIT_TERMINAL_PROMPT=0` 執行 Git，無法跳出終端機詢問帳密。手動輸入一次成功，不代表憑證已保存。請完成第 2 節的 `gh auth setup-git`，並通過禁止互動的測試。

提供給代理執行環境的 `GH2_TOKEN` 不會自動設定到你自己電腦上的 Git。

### GitHub 拒絕帳密登入

HTTPS Git 驗證不能使用 GitHub 帳號密碼。若手動使用 PAT，Username 填 GitHub 使用者名稱 `kibymo`，Password 欄位填有效 Token；不要把 Token 貼到聊天或寫進儲存庫。Fine-grained PAT 需授予目標 `zmk-config` 儲存庫的 Contents: Read and write。日常建議改用第 2 節的瀏覽器登入。

### 一小時後又要求登入

先前的暫時解法是：

```bash
git config --local credential.helper 'cache --timeout=3600'
```

這只在記憶體暫存一小時，逾時或重開機後可能失效。GitHub CLI 登入搭配 `gh auth setup-git` 才是避免反覆手動輸入的建議設定。不建議用明文 `credential.helper store` 當作長期解法。

### 啟動時出現 zygote／管線損壞訊息

這可能來自自動開啟瀏覽器的程序，不能單憑這些訊息判定 Python 服務失敗。先手動在既有瀏覽器開啟終端機印出的本機網址；若頁面可以使用，繼續操作即可。若連不上，確認 Python 指令仍在執行，並查看其輸出。不要為了這些訊息停用瀏覽器 sandbox。

## 6. 程式與第三方內容

本工具位於 `tools/keymap-editor/`：`server.py` 為本機服務，`dashboard.html`、`dashboard.js` 為 Git 操作介面。`site/` 為作者已發布網頁的離線編譯資產，並非最新版完整原始碼；保留 `LICENSE-upstream.txt` 及各資產授權註記。編輯流程不依賴作者的 GitHub API 後端，推送仍需要連線 GitHub。

## 參考文件

- [GitHub CLI 登入與 Git 憑證設定](https://docs.github.com/en/github-cli/github-cli/authenticating-with-github-cli)
- [GitHub CLI 登入與憑證儲存行為](https://cli.github.com/manual/gh_auth_login)
- [File System Access API 與 Brave 注意事項](https://developer.chrome.com/docs/capabilities/web-apis/file-system-access)
- [Brave File System API 旗標紀錄](https://github.com/brave/brave-browser/issues/18979)
