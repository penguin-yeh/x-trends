# x-trends 原始檔（source 分支）

這個分支放產生 x-trends 網頁需要的原始檔，`main` 只放網站本身。2026-12-16 起由 Claude 的排程接手（原本是 Grok 的 X Researcher），原始檔從 Grok 的 Drive 備份搬來。

## 內容

- `build.py`：把 `data/*.json` 組成單檔網頁（原 Grok 版本，未改）。
- `scripts/splice_day.py`：只產生一天，插進現有的 `index.html`，保留網頁裡更早的日子（10/28 起的舊資料 JSON 已不在，不能整份重建）。非 X 網址的按鈕顯示「查看來源 ↗」。
- `scripts/add_ai_picks.py`、`publish.sh`、`README.md`：Grok 時期的工具和規格，`publish.sh` 的路徑是 Grok 主機的 `/workspace/...`，這裡不能直接用。
- `tech-accounts.json`：工程師名單。
- `data/YYYY-MM-DD.json`：每天的資料（12/12 起）。
- `x-reported-topics.json`：去重檔（當天已收的話題 id 和名稱，`tech.since_id`、`tech.pending` 沿用 Grok 的）。

## 每次更新的流程

1. clone `source` 分支到 `src/`，clone `main` 到 `site/`。
2. 用網路新聞搜尋找新話題（目前沒有 X 讀取工具），避開當天和前一天 JSON 已收的項目，寫或更新 `data/<今天>.json`：新項目 `first_seen` 填當下整點、`is_new_hourly: true`；沒有趨勢資料時 `trends` 留空，不寫互動數。
3. `python3 -I src/scripts/splice_day.py src src/data/<今天>.json site`
4. 在 `site/` commit `index.html` 和 `<今天>.html`，推 `main`；用 `gh api repos/penguin-yeh/x-trends/deployments` 確認 Pages 部署成功（這個環境連不到 github.io）。
5. 更新 `x-reported-topics.json`，把新的資料和去重檔 commit 回 `source` 分支。
6. link-hub：`scripts/add_link.py --category X --bot "X Researcher" --title "X 更新 HH:00（新增 N 則）" --href "https://penguin-yeh.github.io/x-trends/?v=YYYYMMDDHH"`，只 commit `data.json`。

這個分支不放密碼或 token。
