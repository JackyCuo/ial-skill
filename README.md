# IAL SKILL v0.5.0

**Interactive Adaptive Learning Skill · 互動式自適應學習技能**

A domain-agnostic, interactive and adaptive learning engine for AI agents.

- **I · Interactive 互動**　先預測、改條件、觀察差異。每次操作都要讓學習者做出判斷。
- **A · Adaptive 自適應**　用實際錯誤、信心與跨日表現，決定下一次要補基礎、做對照或換情境。
- **L · Learning 學習**　分開驗證看得懂、想得起來，以及換個例子會不會用。
- **SKILL 技能**　把上述教學流程、離線互動教材與本機紀錄工具封裝成 Codex 可調用的技能。

## 網頁 Demo · 四種教學方式

**[線上體驗四種教法](https://jackycuo.github.io/ial-skill/)** · 離線使用可下載 [demo/index.html](demo/index.html) 後以瀏覽器開啟。重新整理即清除本輪紀錄。

| 科目 | 教法 | 動手做 |
|---|---|---|
| 物理 | 直覺修正 | 比較預測和彈簧週期 |
| 計概 | 逐步追蹤 | 每次移動一個 byte，找出位移歸零的位置 |
| 英文 | 最小差異對照 | 切換兩個名詞的單複數，看哪個會改變動詞 |
| 西洋史 | 史料交叉比對 | 閱讀兩份自編材料，判斷結論的證據範圍 |

## 直覺修正

「物塊重四倍，來回也要花四倍時間嗎？」先選答案，再選理由。拖動滑桿比較 1、4、9 kg 的週期，重新選出能解釋觀察的規則。最後反過來把物塊變輕，測試這條規則能否用在新情境。

```mermaid
flowchart TD
    A[先預測再說理由] --> B{有明確依據嗎}
    B -->|有| C[只改一個條件檢查假設]
    B -->|還沒有| D[觀察一組示範]
    C --> E[用自己的話修正規則]
    D --> E
    E --> F{換題後能獨立判斷嗎}
    F -->|仍有疑慮| G[找出最難接受的一步]
    G --> C
    F -->|可以| H[隔天再驗證]
```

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

## 系統如何調整教法

左邊追蹤同一科目的知識點，右邊比較不同教法的跨日表現。新科目可以試用先前的教法，仍需重新驗證能力。

```mermaid
flowchart TD
    A["完成測驗並匯入答案"] --> B["SQLite 私人紀錄"]
    B --> C["按科目和概念整理"]
    B --> D["按教學方法整理"]
    C --> E["找出弱點與複習日期"]
    D --> F{"比較資料足夠嗎？"}
    F -->|足夠| G["提出候選教法"]
    F -->|不足| H["保留原有做法"]
    E --> I["教師安排下一輪"]
    G --> I
    H --> I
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

## 在 Codex 使用

把 [skills/ial-skill](skills/ial-skill) 整個目錄複製到目標專案的 `.agents/skills/`。從舊版移植時，確認自己的修改已備份，再停用舊的 `ial-core` 副本，避免兩個版本同時觸發。保留原本的學習資料目錄即可續用。

在新的工作階段試用：

> $ial-skill 用 15 分鐘教我機會成本。先讓我做選擇，再換一個情境，最後測試我能不能自己說出原因。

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
```

私人紀錄預設存在工作目錄的 `.ial/study.db`。跨專案使用時為同一人設定固定的 `IAL_HOME`，不同人請分開。停止寫入後備份整個資料目錄。資料未加密，請勿提交到 Git。離線 HTML 內含答案，適合自學。作答後需匯入，沒有背景同步。

## 研究與實作順序

1. [從個人觀察建立研究問題](docs/01-observations.md)
2. [把研究問題轉成跨科教學流程](skills/ial-skill/references/teaching.md)
3. [如何驗證保留與遷移](docs/03-evaluation.md)

本專案以可追溯的規則調整教學。尚無正式對照研究證明特定方法對所有人有效。

## v0.2.0 · 分開看辨認與回想

[英文混合範例](examples/recall.json) 先做無提示短答，再點選。短答欄位 `accept` 只接受列出的字串，忽略首尾空白，保留大小寫。請把合理拼法列完整。申論另評。選擇題使用從 0 開始的 `key`。每題一分，明確選「想不起來」記零分，未完成不能送出。

- `scores` 按科目及練習 practice、正式 formal、修復 repair、延遲 delayed 分列 [答對, 總題數]。
- `by_task` 拆開 choice 與 recall，另列 high_errors / high。未填信心不納入 high。
- `cross_day` 依本機登記日距最近一次非 delayed 活動的日數分組。按題次計算，可能重複測到同一概念。缺乏先前活動或同日測驗不列入。
- `plan` 依答題與信心安排對照、引導、回想、遷移。間隔 1、3、7、14、30 天，只有到期的 delayed 成功才延長。
- 可用 method 註明實際教法 contrast、simulation 或 example。每次非延遲活動後的首次跨日答題納入 method_evidence，猜對不算策略成功。至少兩種方法各有五筆、領先至少 10 個百分點才產生 trial_method。此推薦混合領域和題型，僅供試用，不能推論效果。

## 製作團隊

- **企劃與製作人**　[JackyCuo](https://github.com/JackyCuo) · 學習方法、產品方向與實作需求
- **AI 協作製作**　OpenAI Codex · 程式開發、互動網頁、文件編寫與測試

## 授權

© 2026 JackyCuo · [MIT License](LICENSE)

本專案的程式、教學文件、Prompt 與網頁 Demo 採用 MIT 授權。使用、修改、散布或商用時，請在副本或實質部分中保留原版權及授權聲明。
