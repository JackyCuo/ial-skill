# IAL Core · 0.1.0

A domain-agnostic, interactive and adaptive learning engine for AI agents.

跨領域 Codex 教學 Skill。用一個微型情境引導預測，再用不同案例獨立驗收。Python 3.10+，僅標準函式庫。

## 試跑

```sh
python3 skills/ial-core/scripts/ial.py build examples/demo.json
# 用瀏覽器開啟輸出的 HTML，作答後下載 JSON
python3 skills/ial-core/scripts/ial.py grade <下載的作答檔>
python3 skills/ial-core/scripts/ial.py plan
python3 -m unittest discover -s tests
```

## 移植

把 skills/ial-core 整個目錄放入目標專案 .agents/skills/ 下。避免覆蓋既有版本。開新工作階段試用「$ial-core 我想用 15 分鐘理解機會成本，先做一題情境預測」。

預設 .ial/study.db 保存單一使用者的題目與答案。可設 IAL_HOME 指向固定的私人目錄。備份時停止寫入再複製整個資料夾。資料未加密，不要發布。頁面離線運作，內含答案，適用自學。提交後需把下載檔交給 Codex。日期採本機登記日。

plan 按領域和模式分開顯示 [答對, 總題數]。依信心及錯誤切換對照、引導、回想與遷移。複習間隔 1、3、7、14、30 天。到期 delayed 成功才延長，猜測與錯誤縮短。未實作跨裝置同步或模型再訓練。

## 怎麼調整教法

在題組 JSON 最外層選填 `"method":"contrast"`、`"simulation"` 或 `"example"`，標示實際採用的對照、模擬或例題教學。這是給教師的紀錄欄位。內建 GUI 提供單選、信心標記、逐題解析與答案匯出，模擬教材由 Codex 視需要另做。

沿用同一 domain 和 concept，隔天以新題組選擇 delayed。每次教學後，只取第一次跨日驗證，猜對不列為策略成功。plan 的 method_evidence 跨科累計 [非猜測答對, 已驗證]。至少兩種方法各有五筆且前兩名相差至少 10 個百分點，才建議下一輪試用 trial_method。這是探索規則，沒有控制題目難度，不能推論因果。

## 開發驗證

`python3 -m unittest discover -s tests -v` 驗證計分、拒絕重複登記、不完整答案、HTML 文字安全、提前複習與跨科統計。題組格式見 examples/demo.json。每次 build 會產生新的測驗 ID。
