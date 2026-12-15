# X 熱門話題（Twitter/X 風格每日網站）

網址：https://penguin-yeh.github.io/x-trends/ （repo：github.com/penguin-yeh/x-trends，發布用 clone 在 `/workspace/x-trends-site`）

頁面頂端有三個分頁，由左到右：**科技圈**（預設：**先「🔥 科技圈熱門話題」（`tech_topics`），後面才是「🧑‍💻 工程師分享」貼文**，公司篩選按鈕只作用在工程師貼文）、**全球熱門**（全球趨勢話題）、**AI 爆紅精選**（當天依時間軸往上加的 AI coding／agent／新模型精選，舊日期沒有資料時顯示空狀態）。右側欄是「現正流行」全球趨勢與「追蹤中的帳號」（依公司分組）。深連結：`#YYYY-MM-DD` 開指定日期的科技圈；`#YYYY-MM-DD/ai` 或 `?tab=ai#YYYY-MM-DD` 直接開 AI 爆紅精選分頁；只寫 `#ai` 則開最新一天的該分頁。

資料（每天一個 JSON）和版面（`build.py`）分開。`build.py` 把 `data/` 裡**所有**日期打包成**一個**自含 HTML（CSS/JS 內嵌、無外部框架）：深色 X 風格、左側欄、中間時間軸卡片、右側「現正流行」。預設顯示最新一天，可用下拉選單、◀ ▶、左側日期、網址 `#YYYY-MM-DD` 或鍵盤 ← → 切換。窄螢幕時左側欄隱藏、「現正流行」移到時間軸下方。

## 資料來源（只用 X 公開讀取工具，不可捏造）
- 趨勢：`x` namespace 的 `get_trends_by_woeid`，`woeid: 1`（全球；X 沒有台灣專屬趨勢榜），`max_trends: 30`。
- 話題：`search_news`（`query` 用趨勢名稱或關鍵字，例如 `Taiwan`、`Arsenal`，`max_age_hours` 24–48）。每則新聞的 `id` 就是話題 id，`url` 為 `https://x.com/i/trending/<id>`。名稱、摘要要翻成繁體中文，只寫新聞摘要裡真的有的內容。
- `get_news` 在共用 X 存取上不可用，用 `search_news` 代替。

## JSON 格式（`data/YYYY-MM-DD.json`）
```json
{
  "date": "2026-10-28",                 // 必填，同檔名
  "label": "10/28（三）",                // 選填，日期選單文字（省略會自動產生）
  "tldr": ["幾句重點…"],                  // 置頂「今日重點」
  "topics": [{
    "id": "2115174978370863473",        // X 新聞 id（去重用）
    "name": "繁中標題",
    "summary": "一兩句繁中說明",
    "category": "體育",                  // 決定頭像 emoji：體育 國際政治 政治 國際 社會 台灣 娛樂 音樂 科技 財經 遊戲 動漫 生活 健康 天氣 犯罪 迷因 其他
    "emoji": "⚽",                       // 選填，覆蓋分類 emoji
    "url": "https://x.com/i/trending/2115174978370863473",
    "first_seen": "08:00",              // 台北時間 HH:MM（早報 08:00；每小時新增例如 14:00）
    "is_new_hourly": false              // true = 每小時檢查新增，卡片加「新」並排在最上面
  }],
  "trends": [{"name": "Arsenal", "url": "https://x.com/search?q=Arsenal"}],   // 當天最新一次抓到的全球趨勢
  "trends_fetched_at": "2026-10-28 08:00 台北時間",

  // ---- 科技區（選填；舊資料沒有這些欄位也能 build，科技圈分頁會顯示「這天還沒有科技區資料」）----
  "tech_topics": [ /* 格式同 topics；category 建議用 AI / 開發 / 晶片 / 資安 / 雲端 / 開源 / 產業 */ ],
  "tech_posts": [{
    "id": "2115200995546566910",
    "author_name": "Felix Rieseberg", "username": "felixrieseberg",
    "company": "Anthropic",                // 卡片公司標籤（顯示用）
    "company_key": "anthropic",            // 決定顏色與篩選按鈕；對應 tech-accounts.json 的 companies
    "role": "Anthropic 工程（Claude 桌面版）",  // 名字下方的職稱小字
    "text": "原文（照 API 回傳，HTML 實體要先 unescape；長文用 note_tweet.text）",
    "summary": "繁中一句摘要",
    "created_at": "2026-10-28 05:56",      // 台北時間（API 的 UTC +8）
    "public_metrics": {"reply_count": 184, "retweet_count": 329, "like_count": 4395, "quote_count": 133, "impression_count": 334289},
    "url": "https://x.com/felixrieseberg/status/2115200995546566910",
    "first_seen": "08:00", "is_new_hourly": false
  }],
  "tech_fetched_at": "2026-10-28 10:00 台北時間",
  "tech_since_id": "2115255973195796908",    // 目前抓到的最新貼文 id（六組查詢合併取最大）

  // ---- AI 爆紅精選（選填；舊資料沒有這個欄位也能 build，分頁會顯示「這天還沒有 AI 爆紅精選。」）----
  "ai_picks": [{
    "batch": "14:40",                       // 顯示用時段標籤；過夜整理用「過夜 23:00–08:00」
    "kind": "hourly",                       // hourly 或 overnight（overnight 排序視為 08:00，排在白天每小時批次下面）
    "items": [{
      "url": "https://x.com/example/status/123",   // 必填，當天去重鍵（twitter.com / mobile 會正規成 x.com）
      "username": "example",
      "author_name": "Example",             // 選填
      "reason": "繁中一句為何收錄（AI coding／agent／新模型等）",
      "like_count": 1234,                   // 選填；也相容 public_metrics 或 likes / repost_count / view_count
      "repost_count": 56,
      "view_count": 78900
    }]
  }]
}
```
排序：`is_new_hourly: true` 的依 `first_seen` 由晚到早排在最上面；其餘話題照檔案順序，工程師貼文依**熱度分數**由高到低（`build.py` 的 `engagement()`：讚 + 2×轉推 + 2×引用 + 回覆）。
`public_metrics` 轉推一律存成 `retweet_count`（API 回傳的是 `repost_count`，要改名；build 也相容 `repost_count`），可另存 `bookmark_count`。
科技圈分頁的區塊順序固定：**科技圈熱門話題在前、工程師分享在後**。

## 工程師貼文熱度門檻（必守）
- **收錄條件：`like_count >= 150` 或 `retweet_count(repost_count) >= 30`**（以當下抓到的 `public_metrics` 判斷）。沒達到的一律不放上網站，就算內容很好。
- 校準（10/28）：留下的最低是 Jaana Dogan 223 讚、Lucas Beyer 251 讚；拿掉的是 33–106 讚、0–4 轉推的貼文（Scott Hanselman 106 讚、Kent C. Dodds 56 讚、Malte Ubl 39–46 讚…）。
- 發布前（早報與每小時）都用 `get_posts_by_ids`（`post.fields: public_metrics`，一次最多 100 個 id，1 次呼叫）重抓當天所有 `tech_posts` 的最新數字寫回 JSON。
- **新貼文還沒熱度 → 放進待觀察清單 `tech.pending`（去重檔），之後每小時重查**，見下方「每小時檢查」。

## 科技區：追蹤名單原則與查詢
**名單原則**（`tech-accounts.json` 的 `principles`）：
- 對象是**夠熱門、有影響力的資深工程師／研究員**，常在 X 分享技術想法、實作、觀點。**在職或已離職都可以**。
- 公司標籤寫**現在的公司**；已離開大廠的寫新公司或「獨立」，職稱註明「前 X」（例如 Jeff Dean：Discovery Loop（前 Google 首席科學家））。
- 純軟／AI 為主；官方帳號不放；純 CEO 宣傳型少放（只留常發技術內容的，例如 Guillermo Rauch、Malte Ubl）。
- 公司不用強制平均，但不要偏某一家（目前任何一家最多 5 人）。
- 用 `get_users_by_usernames` 確認帳號存在（一次最多 100 個）；用合併 `search_posts_all`（start_time 兩週前、max_results 100）抽查近兩週有原創貼文，沒發文的先不放（例如 Karpathy、LeCun 目前都搜尋不到近兩週原創貼文，有發再加）。
- 名單目前 51 人：Google/DeepMind 5、SpaceX/xAI 5、Anthropic 4、OpenAI 4、Meta 3、Microsoft/GitHub 3、Vercel 3、Stripe 2、Cloudflare 2、NVIDIA 1、AWS 1、Shopify 1，加上「前大廠／新創」7（Jeff Dean、Chollet、Soumith、Horace He、Jared Palmer、Mitchell Hashimoto、Carmack）與「獨立開發者」10（Simon Willison、swyx、ThePrimeagen、DHH、Armin Ronacher、antirez、Thorsten Ball、Kent C. Dodds、Sebastian Raschka、Sunil Pai）。
- `companies` 定義每家（含 `exbig` 前大廠／新創、`indie` 獨立開發者）的顯示名稱與顏色；每個帳號有 `company_key`（篩選與顏色）、`company`（卡片上顯示的現職）、`note`（職稱／代表作）、`evidence`。`removed` 記錄拿掉的帳號與原因。改名單時要同步改 `query_groups`。
- 網站的篩選按鈕（全部＋各公司／前大廠／獨立）、卡片顏色、右側「追蹤中的帳號」分組都由 `tech-accounts.json` 與當天貼文自動產生，不用改 build.py。

**查詢**：`search_posts_all`，**六組合併查詢**（字串直接用 `query_groups`，每組 150–200 字，遠低於 1024 上限）：
  - A Google/DeepMind + Cloudflare + Shopify + NVIDIA、B SpaceX/xAI + Stripe + AWS、C Anthropic + OpenAI、D Meta + Microsoft/GitHub + Vercel、E 前大廠／新創、F 獨立開發者
  - 每組都是 `(from:a OR from:b …) -is:retweet -is:reply`
  - 參數：`max_results: 25`（早報抓 24 小時用 100）、`sort_order: "recency"`、`post.fields: "created_at,public_metrics,author_id,referenced_tweets,note_tweet"`、`expansions: "author_id"`、`user.fields: "username,name"`
  - 早報用 `start_time` = 24 小時前（UTC ISO）；每小時用 `since_id` = 去重檔的 `tech.since_id`（貼文 id 依時間遞增，六組共用一個）。
  - 回傳的 `next_token` 常常有但下一頁是空的；只有一頁剛好滿額時才翻頁。

**科技圈熱門話題（`tech_topics`）**：**不限追蹤名單或特定公司**，是整個科技業此刻在 X 上熱烈討論的話題／議題（AI、軟體開發、開發者工具、新創與募資、資安、科技政策、大廠動態等）。
  - 用 `search_news` 廣泛關鍵字（`max_results: 10`，`max_age_hours` 早報 30–36、每小時 3），早報 4–5 次，例如 `"AI"`、`"software developers coding"`、`"cybersecurity hack vulnerability"`、`"tech startup funding regulation Apple Amazon"`、`"tech policy AI regulation"`；看回傳的 `contexts.topics`（Technology、AI…）確認是科技類。
  - 也看全球趨勢（`get_trends_by_woeid`）裡科技相關的項目，再用該名稱 `search_news`。
  - 依熱度與重要性挑 6–10 則（同一事件只放一則；重大漏洞、AI 模型／工具發表、大額募資與融資、政策、引起開發者大辯論的議題優先；股價、加密貨幣跳過）。`category` 用 AI / 開發 / 開發工具 / 資安 / 政策 / 產業 / 晶片 / 雲端 / 開源；新類別可用 `emoji` 欄位指定圖示。
- 挑工程師貼文：優先技術見解、實作心得、工程流程、自己做的工具或開源專案發表、研究；越長越有內容越好。跳過回覆、轉推、純連結／圖片、一兩句的梗或閒聊、生活政治、活動／招募／產品行銷短文、同一則重發（留互動多的）。同一人一天最多 2 則，各類別盡量都有。

## X 額度估算（每分鐘 30、每天 1000）
- 早報：趨勢 1 + 全球 `search_news` 3–5 + 科技貼文 6 + 重查熱度 1 + 科技 `search_news` 4–5 ≈ **15–18 次**。
- 每小時：趨勢 1 + 全球 `search_news` 1–2 + 重查熱度 1（`get_posts_by_ids`）+ 科技貼文 6（since_id）+ 科技 `search_news` 2 ≈ **11–12 次**（上限 13）。
- 一天 ≈ 18 + 14 × 12 ≈ 185 次（最多約 200），遠低於 1000。

## 每天 08:00 早報（新增一天）
1. `get_trends_by_woeid` woeid 1 + 幾次 `search_news`（含 `Taiwan` 以收台灣相關新聞），挑 6–8 則最重要的話題。
2. 科技區：六組 `search_posts_all`（`start_time` 24 小時前）挑工程師實質分享，**只收達到熱度門檻的**（目標 10–20 則，寧缺勿濫；不偏某一家，沒料的可以 0）；內容合格但還沒達門檻、且發文不到 12 小時的放進 `tech.pending`；4–5 次廣泛的科技 `search_news`＋趨勢中的科技項目，挑 6–10 則全科技業熱門話題。
3. 寫 `data/YYYY-MM-DD.json`：每則 `first_seen: "08:00"`、`is_new_hourly: false`；`trends` 放剛抓到的趨勢；`tech_since_id` 放六組回傳中最大的 `meta.newest_id`；寫 `tldr`（第一句放科技圈重點）。
4. 覆寫去重檔 `/cursor/stores/store-16ed5666-e576-4203-84c1-0dc5060325c2/x-reported-topics.json`：
   `{"date":"YYYY-MM-DD","topics":[{"id","name"}],"tech":{"topics":[{"id","name"}],"posts":[{"id","username","summary"}],"since_id":"…","pending":[{"id","username","created_at","summary","added","post":{…完整 tech_posts 物件…}}]}}`
   （`posts` 只放已上網站的；`pending` 是內容合格但熱度未達門檻、等待重查的貼文）
5. `./publish.sh`（見下方）。

## 每小時檢查（追加新話題）
1. 再抓一次趨勢與 `search_news`。
2. 讀去重檔；若 `date` 不是今天，視為空清單。只有 id 不在清單裡、而且確實是新的大話題才追加（同一事件的不同新聞 id 視為重複，不追加）。
3. 沒有新話題：什麼都不做（不 build、不 push、不通知）。
4. 有新話題：在當天 JSON 的 `topics` **追加**（不要刪改舊的），`first_seen` 用當下整點台北時間（例 `"14:00"`）、`is_new_hourly: true`；同時更新 `trends`、`trends_fetched_at`，必要時補一句 `tldr`。若當天 JSON 還不存在（早報失敗），就照早報格式先建立。
5. 把新話題的 `{id,name}` 加進去重檔，然後 `./publish.sh`。

### 每小時的科技區（重點：在職工程師的實質分享）
0. **先重查待觀察清單**：把去重檔 `tech.pending` 的 id 和當天 JSON 所有 `tech_posts` 的 id 一起丟一次 `get_posts_by_ids`（`post.fields: public_metrics`，1 次呼叫）。
   - 已上網站的貼文：更新 `public_metrics`（只更新數字不算新內容，不單獨觸發發布／通知）。
   - pending 裡**達到熱度門檻**的：用存好的 `post` 物件（更新 `public_metrics`）追加進 `tech_posts`，`first_seen` = 當下整點、`is_new_hourly: true`，移到 `tech.posts`，算「值得通知」。
   - pending 裡**發文超過 12 小時仍未達標**、或已被刪除（`errors[]`）的：從 pending 移除，不再追。其餘留著下小時再查。pending 最多 30 則（超過就丟最舊的）。
1. 六組 `search_posts_all` 用 `since_id` = 去重檔 `tech.since_id`（沒有就用 `start_time` 1 小時前）；廣泛科技 `search_news` 2 次（`max_age_hours: 3`，例如 `"AI"`、`"software developers security"`），話題不限追蹤名單。
2. 不論有沒有新內容，都把 `tech.since_id` 更新成這次回傳的最大 `meta.newest_id`（避免下次重抓）。可以放心前進：還沒熱度的好貼文已經存在 `tech.pending`，不會因為 since_id 前進而漏掉。
3. **值得通知的新科技內容**（符合才追加、才通知）：
   - 名單上的人（在職或前大廠／獨立）發了**有實質內容、且達到熱度門檻的原創貼文**（內容合格但未達門檻 → 放進 `tech.pending`，不追加、不通知）：技術見解、實作心得／踩雷、工程文化或流程（例如面試改革、agent 開發原則）、自己做的工具或開源專案、研究發現、對業界的具體評論。越長、越有內容越好（長文看 `note_tweet.text`）。
   - 不算：回覆、轉推、只有連結／圖片、一兩句閒聊或梗、生活與政治、活動／直播／招募宣傳、產品行銷短文、同一則重發（留互動多的）。一小時內通常 0–3 則。
   - **新的科技話題**：`search_news` 出現 id 不在 `tech.topics`、也不是已收話題的同一事件。只是舊話題的新貼文不單獨成為通知理由。
   - 盡量讓各公司都有機會出現；同一家一小時內超過 2 則時只收最有內容的。
4. 追加的 `tech_posts`/`tech_topics` 設 `first_seen` = 當下整點、`is_new_hourly: true`，`tech_posts` 要填 `company`、`company_key`、`role`（從 `tech-accounts.json` 帶）；把 id 加進去重檔的 `tech.posts`/`tech.topics`，更新 `tech_fetched_at`、`tech_since_id`，然後 `./publish.sh`。
5. 全球與科技都沒有新東西：只更新去重檔的 `since_id` 與 `pending`（數字更新可寫回 JSON），不 build、不 push、不通知。

## AI 爆紅精選

兩段排程把精選寫進當天 JSON 的 `ai_picks`，再發布到這個網站當時間軸，**不要在 chat 傳訊息**（發布失敗才通知）。主題：AI coding、coding agents、新模型、本地／開源模型、agent 工具。每則要有作者帳號、x.com 連結、一句繁中收錄理由；讚／轉推／觀看數有抓到再附上。不可捏造內容。

- 過夜整理：約 08:17（台北時間），5–10 則，涵蓋約 23:00–08:00，`--batch "過夜 23:00–08:00" --kind overnight`
- 白天每小時：08:40–22:40（台北時間），每次 3–7 則，`--batch "14:40"`（當下時段）`--kind hourly`

同一個批次標籤再跑一次會把新則併進既有那一組。顯示時依時段由新到舊，最新一批在最上面。

### 寫入當天資料

把該次精選存成 JSON（陣列，或 `{"items":[...]}`，欄位見上方 `ai_picks`），然後：

```bash
python3 scripts/add_ai_picks.py \
  --picks /tmp/ai-picks.json \
  --batch "14:40" \
  --kind hourly
```

過夜整理把 `--batch` 改成 `"過夜 23:00–08:00"`、`--kind overnight`。可加 `--date YYYY-MM-DD`（預設今天，Asia/Taipei）。

腳本會：

1. 若當天的 `data/YYYY-MM-DD.json` 還不存在（例如 08:17 早於 09:00 早報），就先建一份合法的空檔（空的 `topics` / `tech_*`，科技圈與全球熱門會顯示空狀態，早報之後會再填）。
2. 以正規化後的貼文 URL 對當天已收錄的則數去重（含 `ai-picks-dedup.json`；日期一換就重置）。
3. 把新則追加到 `ai_picks`，更新去重檔，並執行 `build.py`（只建本機 HTML，不發布）。若該批全部是重複則，資料檔不改，結束碼 0。`--no-rebuild` 可跳過建置。

然後照下面「建置與發布」執行 `./publish.sh`。

### 更新 Link Hub

連結加在每日連結總站 repo `penguin-yeh/link-hub`（clone 在 `/workspace/link-hub`）。先 `git pull --rebase`，遵守該 repo 的 `README.md` 與 `STYLE.md`，**只透過** `scripts/add_link.py` 寫入，不要手改 `data.json`。只 commit `data.json` 並 push 到 `main`，再用 curl 確認上線。

`add_link.py` 的去重鍵是 `(category, slot)`。未指定 `--slot` 時等於類別名稱，所以早報／晚間整理（都是 `--category X`、不加 slot）仍會互相取代。AI 爆紅精選必須加 `--slot ai-picks`，才不會蓋掉當天的「X 早報」或「X 晚間整理」。前端會列出同一類別的多筆連結。指令：

```bash
cd /workspace/link-hub
git pull --rebase
python3 scripts/add_link.py \
  --date 2026-11-25 \
  --category X \
  --slot ai-picks \
  --bot "X Researcher" \
  --title "AI 爆紅精選" \
  --href "https://penguin-yeh.github.io/x-trends/?v=202611251440#ai"
```

`--date` 用當天日期；`--href` 的 `?v=YYYYMMDDHHMM` 是快取破壞（對齊早報 `?v=YYYYMMDD`、晚間 `?v=YYYYMMDD21` 的寫法），`#ai` 會打開 AI 爆紅精選分頁。同一天重複跑會更新這一筆（不會動到「X 早報」／「X 晚間整理」）。`--bot` 用 `X Researcher`。

## 建置與發布
- 只建置預覽：`python3 build.py`（輸出 `<最新日期>.html`；`-o` 指定路徑）。
- 發布：`./publish.sh ["commit 訊息"]` → 產生 `/workspace/x-trends-site/YYYY-MM-DD.html` 與 `index.html`，commit 並 push 到 `main`。GitHub Pages（main 分支根目錄）約 1 分鐘內更新，可用 `curl -s https://penguin-yeh.github.io/x-trends/ | grep -c <新話題 id>` 確認。舊日期的 HTML 會保留。
- box 上的 `gh` 已登入 penguin-yeh。
- 截圖檢查（選用）：`google-chrome --headless=new --no-sandbox --screenshot=/tmp/x.png --window-size=390,2400 "file://$PWD/YYYY-MM-DD.html"`

## 連結設計
照 daily-news：一律純 `<a href rel="noopener noreferrer">`、不加 target（sandboxed iframe 會擋 `_blank`），JS 只在允許彈窗時改開新分頁。x.com 不允許被嵌入框內，在預覽框內點開若被拒，長按複製連結到瀏覽器開。

## 檔案
- `data/*.json`：每日資料
- `tech-accounts.json`：科技區追蹤名單、數字 id、分組查詢字串、拿掉的帳號
- `ai-picks-dedup.json`：當天已收錄的 AI 精選 URL（由 `scripts/add_ai_picks.py` 維護，隔日重置）
- `scripts/add_ai_picks.py`：把一批 AI 精選追加進當天 JSON、去重、本機 rebuild
- `build.py`：產生器
- `publish.sh`：建置 + 複製到 x-trends-site + push
- `YYYY-MM-DD.html`：本機預覽輸出
