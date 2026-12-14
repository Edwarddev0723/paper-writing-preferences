**[English](README.md)** · [安裝](#安裝) · [示範](examples/zh-TW/from-notes.md) · [圖庫](references/gallery.md) · [試評](evals/PILOT.md) · [MIT](LICENSE)

<a href="examples/zh-TW/from-notes.md">
  <picture>
    <source media="(max-width: 560px)" srcset="assets/cover-mobile.svg">
    <img src="assets/social-preview.svg" width="100%" alt="Paper Writing Preferences 論文寫作與架構圖。兩組室溫最後同為 24 °C。原稿宣稱更準，修訂後指出兩組讀值的變化方向相反。">
  </picture>
</a>

**Paper Writing Preferences** 是一套支援繁體中文與英文論文的 Codex Skill。從研究筆記起稿，讓讀者順著架構圖看懂方法，對照公式重算範例，再核對結論有哪些實驗支持。

[Skill 指令](SKILL.md)與使用指南採用英文。除非你要求翻譯，修稿時會沿用原稿語言。繁中稿件採用臺灣學術用語，詳見[繁中改寫對照](examples/zh-TW/edits.md)。

[看方法章示範 →](examples/zh-TW/from-notes.md)　[先試改一句 →](#試改一句)

## 為什麼要改這句？

> **原稿**　加入溫差後，預測更準確。
>
> **改寫**　兩組的末次讀值均為 24 °C。甲每次升溫 1 °C，乙每次降溫 1 °C。

[兩筆合成資料](examples/evidence/observations.csv)足以算出溫差。要判斷預測準確度是否提高，還需比較兩種模型在相同測試樣本上的預測。下圖以甲為例，將末次讀值和兩段溫差組成模型輸入。

<picture>
  <source media="(max-width: 560px)" srcset="assets/gallery/02-overview-85mm.svg">
  <img src="assets/gallery/02-overview-178mm.svg" width="100%" alt="甲的三次讀值為 22、23、24 °C。上路保留末次值 24，下路計算兩段溫差，兩者均為 +1。">
</picture>

[單欄 SVG](assets/gallery/02-overview-85mm.svg) · [訓練與推論](assets/gallery/04-train-infer-178mm.svg) · [八種圖稿與三種欄寬（英文解說）](references/gallery.md)

## 安裝

**安裝穩定版。** [下載 v1.2.0](https://github.com/Edwarddev0723/paper-writing-preferences/releases/download/v1.2.0/paper-writing-preferences-v1.2.0.zip)，將檔案的 SHA-256 與 [SHA256SUMS](https://github.com/Edwarddev0723/paper-writing-preferences/releases/download/v1.2.0/SHA256SUMS) 比對。解壓縮後將其中的 `paper-writing-preferences` 資料夾放入 `~/.agents/skills/`，確認資料夾內第一層有 `SKILL.md`。

**用 Git 追蹤 main 分支。** 如需持續更新，可在 macOS 或 Linux 的 Bash 或 Zsh 執行以下指令。已有同名 Skill 時，請直接更新既有安裝，避免重複載入。

```sh
(
  dest="$HOME/.agents/skills/paper-writing-preferences"
  mkdir -p "$HOME/.agents/skills" &&
    git clone https://github.com/Edwarddev0723/paper-writing-preferences.git "$dest" &&
    python3 -B "$dest/scripts/verify_release.py"
)
```

開啟新的 Codex 對話並選用 `$paper-writing-preferences`。若未出現，確認 [Skill 目錄](https://developers.openai.com/codex/skills/)後重新啟動 Codex。閱讀指引無須安裝套件，本機檢查工具使用 Python 3.9 以上的標準函式庫。

## 試改一句

不需上傳論文，先把下面的指示貼到 Codex。

```text
$paper-writing-preferences 請改成一句正式的論文文字，保留判定條件。
原稿「分數超過門檻就保留，剛好等於門檻就拿掉。」
```

可改為「**分數高於門檻時予以保留，等於門檻時予以排除。**」原稿未說明如何處理低於門檻的分數。

## 從章節到交件

| 工作 | 可搭配原稿直接使用的指示 |
| --- | --- |
| [緒論與相關研究](references/writing.md) | 每項貢獻對應一項困難與能檢驗它的比較。先說明最接近的前作做到哪裡 |
| [整章審查](references/chapter-review.md) | 先單讀架構圖與圖說，再從正文和公式重建流程。列出矛盾的位置、影響和未能驗證的範圍 |
| [正式語體](references/tone.md) | 刪除口語與預防質疑的句子。保留改變解讀的限制，不補造主詞和方法動機 |
| [研究方法](references/figures.md) | 由同一個例子引出總圖，細圖保留所有入口與出口。正文接到公式，圖說交代分支與適用階段 |
| [實驗與證據](references/evidence.md) | 核對分母、切分、單位與反例。分開呈現整體差異與逐筆轉移 |
| [交件前檢查](references/format.md) | 保留原圖、公式和 Loss 符號。先核對物件與正文，再看實際排版 |
| [個人偏好](references/preferences.md) | 從已採用的改稿整理偏好，另列只從範例觀察到、仍待確認的事項 |

八種圖稿各有 [85 mm](assets/gallery/02-overview-85mm.svg)、[150 mm](assets/gallery/02-overview-150mm.svg)、[178 mm](assets/gallery/02-overview-178mm.svg) 版本。單欄版重新排版，圖庫另附圖前導讀、圖說和後續解釋。

## 連同架構圖一起審查整章

可先用[合成章節](evals/chapter.md)練習。審查自己的論文時，請附上同一版本的原稿與圖檔，並指定哪些內容可以修改。

> $paper-writing-preferences 請唯讀審查本章。先單讀每張圖與圖說，再依公式重建流程，核對實驗是否檢驗了章首提出的方法。先說明能否交稿，再列出各處矛盾的位置、影響及待補證據。

## 用自己的方法畫圖

以室溫預測為例，訓練與推論使用相同的模型輸入。只有訓練階段會用標籤 *y* 計算損失，並更新參數 *w* 和 *b*。

<picture>
  <source media="(max-width: 560px)" srcset="assets/gallery/04-train-infer-85mm.svg">
  <img src="assets/gallery/04-train-infer-178mm.svg" width="100%" alt="訓練時由標籤 y 和預測機率 p 計算損失 L。推論時固定 w 和 b，輸出預測機率 p。">
</picture>

附上已確認的方法段和欄寬，再指定要解釋的差異。例如下列指示可用於新圖。

> $paper-writing-preferences 依附件方法段製作 150 mm 可編輯 SVG 總圖，另畫一張 85 mm 局部圖，展開兩個分支如何合併。標出只在訓練時可用的訊號、損失與更新對象。兩圖沿用相同符號，附上圖前引導、獨立圖說與圖後推導。缺少定義的連線列在稿外，不自行補上。

已有定稿圖時可改用「保留原圖與 Loss 符號，只核對圖說、公式與正文」。下方的 `render_gallery.py` 僅重建室溫教學圖，不能直接讀取方法段產圖。

## 檢查哪些內容

在 Skill 目錄執行，稿件路徑請改成自己的檔案。工具不會修改輸入文稿。

```sh
python3 scripts/inspect_docx.py manuscript.docx
python3 scripts/check_draft.py before.docx after.docx --keep "IoU"
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --lang zh-TW --figure 02-overview --width 85 --output-dir "$HOME/paper-figure-examples"
```

字型統計無法取代實際分頁。來源文字與雜湊一致也不表示原文支持主張。請另核對[測試結果與限制](evals/PILOT.md)。本機設定不進入儲存庫，請勿上傳原稿、批註或私人案例。

## 試評結果

[50 題寫作練習](evals/cases.jsonl)與[六題長段落練習](evals/transfer.jsonl)均為虛構情境。舊版兩輪代理盲評以平手居多。[v1.2 的檢查](evals/PILOT.md#version-12)另涵蓋三題配對改稿和一份合成章節，尚未進行人工偏好評測。可依[評估流程](evals/README.md)自行比較。

[回報最小案例](CONTRIBUTING.md) · [資料保護](SECURITY.md) · [版本紀錄](CHANGELOG.md) · [發布檢查](RELEASE.md)
