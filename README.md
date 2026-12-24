# IAL SKILL

**繁體中文** · [English](README.en.md)

**Interactive Adaptive Learning Skill · 互動式自適應學習技能**

A domain-agnostic, interactive and adaptive learning engine for AI agents.

- **I · Interactive 互動**　先預測、改條件、觀察差異。每次操作都要讓學習者做出判斷。
- **A · Adaptive 自適應**　用實際錯誤、信心與跨日表現，決定下一次要補基礎、做對照或換情境。
- **L · Learning 學習**　分開驗證看得懂、想得起來，以及換個例子會不會用。
- **SKILL 技能**　把上述教學流程、離線互動教材與本機紀錄工具封裝成各種 AI agent 都能讀的技能。

## 網頁 Demo · 四種教學方式

**[線上體驗四種教法](https://jackycuo.github.io/ial-skill/)** · 離線使用可下載 [demo/index.html](demo/index.html) 後以瀏覽器開啟。重新整理即清除本輪紀錄。四科都先預測再動手，預測不計分。

| 科目 | 教法 | 動手做 |
|---|---|---|
| 物理 | 直覺修正 | 比較預測和彈簧週期 |
| 計概 | 逐步追蹤 | 預測下一個位址落在哪裡，再每次移動一個 byte 驗證 |
| 英文 | 最小差異對照 | 預測哪個名詞決定動詞，再切換單複數驗證 |
| 西洋史 | 史料交叉比對 | 預測兩份自編材料會寫什麼，再判斷結論的證據範圍 |

## 直覺修正

「物塊重四倍，來回也要花四倍時間嗎？」先選答案，再選理由。拖動滑桿比較 1、4、9 kg 的週期，重新選出能解釋觀察的規則。最後反過來把物塊變輕，測試這條規則能否用在新情境。

答錯時，AI 先問你想重新檢查哪一步，不直接點名錯在哪裡，再給對照或示範，最後換新題驗證。你也可以隨時要求直接解答。

完整步驟見[通用 Prompt 的直覺修正](skills/ial-skill/references/universal-prompt.md#直覺修正)。

通用 Prompt 可追問自述理由。網頁示範使用預設選項，沒有自動判讀自由文字或跨日追蹤。預測與修正不計分，首次驗收和修復成績分開保留。

## 一堂課如何運作

先問一個能看出差異的問題。例如學習分頁時，位址從 1023 變成 1024，每頁 1024 bytes，頁號和位移各會怎麼變？先預測，再操作，最後換一組數字獨立驗收。

```mermaid
flowchart TD
    A["學習目標與既有進度"] --> B{"有到期觀念嗎？"}
    B -->|有| C["先不給提示，試著回想"]
    B -->|沒有| D["給新情境，預測結果"]
    C --> E["操作、比較與解釋"]
    D --> E
    E --> F{"換題後能獨立回答嗎？"}
    F -->|還不能| G["找出誤解，換一種示範"]
    G --> E
    F -->|能| H["安排跨日驗證"]
    H -.->|下次學習| B
```

時間再短，一堂課也有四步：**先試、回饋、獨立驗收、結算**。其餘依時間增減。

## AI 會叫出互動介面

技能要求 AI 使用平台現有的介面，不只用文字發問，依序選用：

1. 平台內建的提問、表單或卡片元件
2. 對話內可顯示的互動頁
3. 用瀏覽器開啟的 HTML 檔
4. 都沒有才用純文字

互動頁先收預測和理由，才顯示結果。最後會有一段可複製的文字讓你貼回給 AI，因為很多平台不會自動回傳頁面上的操作。

## 系統如何調整教法

左邊追蹤同一科目的知識點，右邊比較不同教法的跨日表現。新科目可以試用先前的教法，仍需重新驗證能力。

```mermaid
flowchart TD
    A["完成測驗並匯入答案"] --> B["SQLite 私人紀錄"]
    B --> C["按科目和概念整理"]
    B --> D["按教學方法整理"]
    C --> E["找出弱點與複習日期"]
    D --> F["列出各教法的原始筆數"]
    E --> I["教師安排下一輪"]
    F -->|僅供參考| I
    I -.->|新題驗證| A
```

**[開啟完整圖解手冊](docs/05-diagrams.md)** · [跨科教學](docs/05-diagrams.md#teaching) · [資料與排程](docs/05-diagrams.md#engine) · [Agent 交接](docs/05-diagrams.md#handoff) · [研究規劃](docs/05-diagrams.md#research)

## 從這裡開始

**[完整公版 Prompt · 複製全文即可使用](skills/ial-skill/references/universal-prompt.md)**

在公版末尾寫「我想學＿＿，希望最後能獨立完成＿＿」。只填主題也可以。科系、學習階段及工具不限。跨平台可攜的是教學指令，互動頁與自動存檔需要相應的執行權限。

- [科系教學示範與人工評分規準](skills/ial-skill/references/subjects.md)
- [其他 Agent 的短入口與交接流程](docs/04-agent-portability.md)

| 範例 | 要驗證的能力 | 可執行的 JSON 題組 |
|---|---|---|
| 計算機概論 | 預測位址轉換與不變量 | [分頁](examples/subjects/computing.json) |
| 量子物理 | 區分振幅、機率與有限次結果 | [測量](examples/subjects/quantum.json) |
| 理論物理 | 推導、量綱與變數比例 | [簡諧振子](examples/subjects/theory.json) |
| 西洋史 | 辨別史料代表性及因果證據 | [自編史料題](examples/subjects/history.json) |

將下方 build 指令的 examples/demo.json 換成表內檔案即可試跑。每份兩題，僅驗證局部能力。完整推導、史論及實作需依規準另評。

## 安裝到你的 AI

核心是通用的 `SKILL.md` 格式，不限 Codex。需要安裝的只有 [skills/ial-skill](skills/ial-skill) 這個資料夾。

| 你用的 AI | 安裝方式 |
|---|---|
| Codex、Muse Code | 整個資料夾複製到專案的 `.agents/skills/` |
| Claude Code | 整個資料夾複製到專案的 `.claude/skills/` |
| ChatGPT、Claude 網頁版 | 把資料夾壓成 ZIP，在 Skills 頁面上傳。能否使用依方案而定 |
| Muse App 或其他只能對話的 AI | 貼上[公版 Prompt](skills/ial-skill/references/universal-prompt.md) 全文 |

壓縮檔最上層要是 `ial-skill` 資料夾：

```sh
cd skills && zip -r ../ial-skill.zip ial-skill
```

聊天介面通常不保留檔案，所以不會自動記住進度。結束時說「完整存檔」，下次把那段內容貼回去就能接續。各平台的差別見[其他 Agent 的使用方式](docs/04-agent-portability.md)。

從舊版移植時，先備份自己的修改，再停用舊的 `ial-core` 副本，避免兩個版本同時觸發。保留原本的學習資料目錄即可續用。

在新的對話試用：

> 用 ial-skill 花 15 分鐘教我機會成本。先讓我做選擇，再換一個情境，最後測試我能不能自己說出原因。

## 離線試跑

需要 Python 3.10 以上，只使用標準函式庫。從專案根目錄執行：

```sh
python3 skills/ial-skill/scripts/ial.py build examples/demo.json
```

在瀏覽器開啟印出的 HTML 檔，完成測驗後下載作答檔。將下方路徑替換為實際檔名。

```sh
python3 skills/ial-skill/scripts/ial.py grade "/path/to/result.answers.json"
python3 skills/ial-skill/scripts/ial.py plan
python3 -m unittest discover -s tests -v
node tests/quiz.cjs && node tests/demo.cjs
```

### 設定考試日期

```sh
python3 skills/ial-skill/scripts/ial.py exam "英文" 2027-01-20
```

科目名稱要和測驗的 `domain` 相同。原本會排到考試當天或之後的複習，自動提前到考前 3 天，留時間分散複習和修復錯誤。考試當天起恢復原本間隔。再執行一次可改日期，省略日期則取消。

### 登記開放題

推導、史論、設計與實作先公布規準和及格分數，由教師評分後登記，同樣會排入複習。

```json
{"id":"2026-01-05-西洋史-史論-1","domain":"西洋史","mode":"formal","concept":"史論","task":"提出一段有證據的短論點","earned":5,"possible":6,"pass_mark":4,"hint_used":false,"confidence":"high"}
```

```sh
python3 skills/ial-skill/scripts/ial.py record "/path/to/event.json"
```

`id` 每次作答取一個新的，重複登記會被拒絕。達到 `pass_mark` 才算通過，用了提示的通過不延長間隔。

### 作廢出錯的題目

```sh
python3 skills/ial-skill/scripts/ial.py void "測驗ID" --item 2 --reason "答案設錯"
```

測驗 ID 在作答檔名與 grade 的輸出裡，題號以測驗頁顯示的為準。省略 `--item` 會作廢整份。原始作答與作廢原因都會保留，成績和複習計畫不再計入。

私人紀錄預設存在工作目錄的 `.ial/study.db`。跨專案使用時為同一人設定固定的 `IAL_HOME`，不同人請分開。停止寫入後備份整個資料目錄。資料未加密，請勿提交到 Git。離線 HTML 內含答案，適合自學。作答後需匯入，沒有背景同步。

## 研究與實作順序

1. [從個人觀察建立研究問題](docs/01-observations.md)
2. [把研究問題轉成跨科教學流程](skills/ial-skill/references/teaching.md)
3. [如何驗證保留與遷移](docs/03-evaluation.md)

本專案以可追溯的規則調整教學。尚無正式對照研究證明特定方法對所有人有效。

## 分開看辨認與回想

[英文混合範例](examples/recall.json) 先做無提示短答，再點選。短答一律排在選擇題前面，按下一題後鎖定。短答欄位 `accept` 只接受列出的字串，忽略首尾空白與全形半形差異，區分大小寫。請把合理拼法列完整。申論另評。選擇題使用從 0 開始的 `key`。每題一分，明確選「想不起來」記零分，未完成不能送出。每題要選信心才能繼續，「想不起來」除外。

進度與提交結果存在瀏覽器，重新整理後接續，提交後不能重做同一份。清除瀏覽資料或換瀏覽器開啟仍可重做，離線頁無法完全防止，重測請產生新題組。

測驗頁預設中文介面。題組 JSON 加上 `"lang":"en"` 就換成英文按鈕與說明，題目內容不會自動翻譯。

- `scores` 按科目及練習 practice、正式 formal、修復 repair、延遲 delayed 分列 [答對, 總題數]。
- `by_task` 拆開 choice、recall 與 open，open 另列累計得分 earned / possible。各類都列 high_errors / high。舊紀錄未填的信心不納入 high。
- `cross_day` 依作答日（舊作答檔沒有時間則用匯入日）距最近一次非 delayed 活動的日數分組。按題次計算，可能重複測到同一概念。缺乏先前活動或同日測驗不列入。
- `plan` 依答題與信心安排對照、引導、回想、遷移。短答或開放題有把握答對就換情境，選擇題答對先改成無選項回想。同一概念的 choice、recall、open 各排各的，選擇題答對不能抵掉短答失敗。間隔 1、3、7、14、30 天，只有到期的 delayed 有把握答對才延長，答對但不確定或用了提示退一級，猜對從頭來。任何模式答錯都改排隔天，練習或修復答對不改變排程。
- 可用 method 註明實際教法 contrast、simulation 或 example。每次非延遲活動後的首次跨日答題納入 method_evidence，猜對不算策略成功。只列原始筆數，不自動推薦教法：樣本少時，效果相同的教法也常看似有高下，而且不同教法用在難度不同的內容上。

## 製作團隊

- **企劃與製作人**　[JackyCuo](https://github.com/JackyCuo) · 學習方法、產品方向與實作需求
- **AI 協作製作**　OpenAI Codex · 程式開發、互動網頁、文件編寫與測試

## 授權

© 2026 JackyCuo · [MIT License](LICENSE)

本專案的程式、教學文件、Prompt 與網頁 Demo 採用 MIT 授權。使用、修改、散布或商用時，請在副本或實質部分中保留原版權及授權聲明。
