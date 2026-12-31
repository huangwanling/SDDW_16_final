# AI 社團活動報名系統

使用 Gradio + SQLite + Groq (`openai/gpt-oss-20b`) 的社團活動報名系統。
## 系統架構

本系統採用分層架構設計，各檔案負責的職責如下：

- `config.py`：設定層（社團清單、名額、人數範圍、字數上限、模型名稱、資料庫檔名，不包含任何邏輯）。
- `ai_client.py`：AI 呼叫與解讀層（讀取 API key、呼叫 Groq、解析 AI 回覆，並提供假的 AI 供測試使用；不包含 SQL 或畫面）。
- `repository.py`：資料層（負責所有 SQL 操作：建表、新增、刪除、查詢報名紀錄與已報名人數；不包含商業規則與 AI 呼叫）。
- `service.py`：應用邏輯層（處理報名與取消報名的各種檢查、錯誤訊息、名額計算與重複報名限制；不包含 SQL、groq、gradio）。
- `ui.py`：介面層（Gradio 網頁畫面，包含報名、各社團名額、取消報名三區；不包含 SQL、AI 呼叫與商業規則）。

## 網頁版（GitHub Pages）

網址：https://huangwanling.github.io/SDDW_16_final/

- 用 Pyodide 在瀏覽器執行同一份 `config.py`、`ai_client.py`、`repository.py`、`service.py`，不需要伺服器。
- `web/`：網頁畫面（`index.html`、`style.css`、`app.js`）、示範用的假 AI（`demo_ai.py`）、連接網頁與應用邏輯的 `bridge.py`。
- `build_site.py`：把需要的檔案集中到 `_site/`。
- `.github/workflows/deploy.yml`：`main` 更新後自動測試、建置並部署。
- repo 和網頁都不含 API key：預設使用示範用的假 AI，使用者也可以自行輸入 Groq API key。
- 報名資料存在各自的瀏覽器，不會跨裝置同步。
