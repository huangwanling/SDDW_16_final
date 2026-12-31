// 只負責畫面：所有檢查、訊息與名額計算都由 service.py 處理。
const PYTHON_FILES = ["config.py", "ai_client.py", "repository.py", "service.py", "demo_ai.py", "bridge.py"];
const STORAGE_KEY = "club-registrations-db";
const $ = (id) => document.getElementById(id);

let pyodide;
let bridge;
let dbPath;

function restoreDatabase() {
  const saved = localStorage.getItem(STORAGE_KEY);
  if (saved) pyodide.FS.writeFile(dbPath, Uint8Array.from(atob(saved), (c) => c.charCodeAt(0)));
}

function saveDatabase() {
  let binary = "";
  for (const byte of pyodide.FS.readFile(dbPath)) binary += String.fromCharCode(byte);
  localStorage.setItem(STORAGE_KEY, btoa(binary));
}

function showQuotas() {
  const rows = JSON.parse(bridge.quotas()).map((values) => {
    const row = document.createElement("tr");
    for (const value of values) row.insertCell().textContent = value;
    return row;
  });
  $("quota-body").replaceChildren(...rows);
}

function handleSubmit(formId, resultId, action) {
  $(formId).addEventListener("submit", (event) => {
    event.preventDefault();
    const button = event.target.querySelector("button");
    button.disabled = true;
    $(resultId).textContent = "處理中…";
    // 先讓「處理中」顯示出來，再執行 Python
    setTimeout(() => {
      try {
        restoreDatabase(); // 其他分頁可能已更新資料
        $(resultId).textContent = action();
        saveDatabase();
        showQuotas();
      } catch (error) {
        console.error(error);
        $(resultId).textContent = "系統發生錯誤，請重新整理後再試。";
      } finally {
        button.disabled = false;
      }
    }, 30);
  });
}

async function loadText(file) {
  const response = await fetch(file, { cache: "no-cache" });
  if (!response.ok) throw new Error(`無法載入 ${file}`);
  return response.text();
}

async function start() {
  try {
    pyodide = await loadPyodide();
    await pyodide.loadPackagesFromImports("import sqlite3");
    const sources = await Promise.all(PYTHON_FILES.map(loadText));
    PYTHON_FILES.forEach((file, i) => pyodide.FS.writeFile(file, sources[i]));
    pyodide.runPython("import sys; sys.path.insert(0, '.')");
    dbPath = pyodide.runPython("from config import DB_PATH; DB_PATH");
    restoreDatabase();
    bridge = pyodide.pyimport("bridge");
    showQuotas();
    $("app").disabled = false;
    $("status").hidden = true;
  } catch (error) {
    console.error(error);
    $("status").textContent = "系統載入失敗，請檢查網路後重新整理。";
  }
}

handleSubmit("register-form", "register-result", () => bridge.register($("name").value, $("message").value, $("api-key").value));
handleSubmit("cancel-form", "cancel-result", () => bridge.cancel($("reg-id").value));
start();
