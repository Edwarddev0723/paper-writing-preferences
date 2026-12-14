# 論文寫作與架構圖

[English](README.md) · [八組圖稿](references/gallery.md) · [品質測試](evals/README.md) · [MIT 授權](LICENSE)

用同一個例子說清楚研究問題，沿著架構圖寫出運算，再回到實驗判斷主張能成立到哪裡。適用於繁體中文學位論文、研究論文和投稿前的圖文審查。

![相同的末次室溫，先前的變化方向相反](assets/gallery/01-pair-178mm.svg)

**原稿**　加入趨勢特徵後，模型就能更準確地預測升溫。

**改寫**　兩組序列的末次室溫均為 24 °C。加入相鄰讀值的溫差後，兩組序列的輸入表示分別為 (24, +1, +1) 與 (24, −1, −1)。

圖中能確認的是兩組輸入已可區分。若要比較預測準確度，還需在相同資料切分下評估兩種方法。

## 安裝與第一次使用

從 GitHub 的 **Code** 複製儲存庫網址，替換下列單引號內的內容。私人專案需先取得存取權限。以下為 macOS 或 Linux 終端機指令。已有同名 Skill 時，只更新原有安裝，避免重複載入。

```sh
REPO_URL='<從 Code 複製的網址>'
mkdir -p "$HOME/.agents/skills"
git clone "$REPO_URL" "$HOME/.agents/skills/paper-writing-preferences"
cd "$HOME/.agents/skills/paper-writing-preferences"
python3 -B scripts/verify_release.py
```

開啟 Codex 新對話，輸入 `$paper-writing-preferences`，附上原稿及需要保留的內容。若找不到，確認目錄含有 [SKILL.md](SKILL.md) 並重新啟動 Codex。文字指引可直接閱讀，本機工具只使用 Python 3.9 以上的標準函式庫。

## 直接試一段

> $paper-writing-preferences 請改成一句正式自然的論文文字，保留所有判定條件。原稿「超過門檻我們才會保留，剛好等於門檻的還是拿掉。」

預期可寫成「僅保留嚴格大於門檻的數值。」等於門檻時仍不符合條件。

## 從章節到交件

| 工作 | 可搭配原稿直接使用的指示 |
| --- | --- |
| [緒論與相關研究](references/writing.md) | 每項貢獻對應一項困難與能檢驗它的比較。先說明最接近的前作做到哪裡 |
| [正式語體](references/tone.md) | 刪除口語與預防質疑的句子。保留改變解讀的限制，不補造主詞和方法動機 |
| [研究方法](references/figures.md) | 由同一個例子引出總圖，細圖保留所有入口與出口。正文接到公式，圖說交代分支與適用階段 |
| [實驗與證據](references/evidence.md) | 核對分母、切分、單位與反例。分開呈現整體差異與逐筆轉移 |
| [交件前檢查](references/format.md) | 保留原圖、公式和 Loss 符號。先核對物件與正文，再看實際排版 |
| [個人偏好](references/preferences.md) | 從已採用的改稿整理偏好，另列只從範例觀察到、仍待確認的事項 |

![總圖保留兩個資料來源，細圖再展開差分運算](assets/gallery/02-overview-178mm.svg)

八種圖稿各有 [85 mm](assets/gallery/02-overview-85mm.svg)、[150 mm](assets/gallery/02-overview-150mm.svg)、[178 mm](assets/gallery/02-overview-178mm.svg) 版本。單欄版重新排版，圖庫另附圖前導讀、圖說和後續解釋。

## 用自己的方法畫圖

附上已確認的方法段和欄寬，再指定要解釋的差異。例如下列指示可用於新圖。

> $paper-writing-preferences 依附件方法段製作 150 mm 可編輯 SVG 總圖，另畫一張 85 mm 局部圖，展開兩個分支如何合併。標出只在訓練時可用的訊號、損失與更新對象。兩圖沿用相同符號，附上圖前引導、獨立圖說與圖後推導。缺少定義的連線列在稿外，不自行補上。

已有定稿圖時可改用「保留原圖與 Loss 符號，只核對圖說、公式與正文」。下方的 `render_gallery.py` 僅重建室溫教學圖，不能直接讀取方法段產圖。

## 檢查哪些內容

在 Skill 目錄執行，稿件路徑請改成自己的檔案。工具不會修改輸入文稿。

```sh
python3 scripts/inspect_docx.py manuscript.docx
python3 scripts/check_draft.py before.docx after.docx --keep "IoU"
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --figure 02-overview --width 85 --output-dir "$HOME/paper-figure-examples"
```

字型統計無法取代實際分頁。來源文字與雜湊一致也不表示原文支持主張。請另核對[測試結果與限制](evals/PILOT.md)。本機設定不進入儲存庫，請勿上傳原稿、批註或私人案例。

[回報最小案例](CONTRIBUTING.md) · [資料保護](SECURITY.md) · [版本紀錄](CHANGELOG.md) · [發布檢查](RELEASE.md)
