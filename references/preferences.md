# 本機寫作偏好

使用者若提供修改前後的句子，先找出影響行文的差別，再用第二個不同題材的短例試套。沿用明示決定，將尚待驗證的偏好留作可選方案。某次因資料不足刪除結果，不能推成所有稿件都不准寫結果。

## 適用層級

| basis | 使用方式 |
| --- | --- |
| explicit | 使用者對此稿明示的偏好 |
| accepted-edit | 使用者確認採用的修改，適用於相似情境 |
| example | 從範例觀察的候選偏好。僅在沒有更強意見時試用 |

每項規則保留一個已選值。新意見與舊選擇衝突時，先列改動對照。禁止從引用的論文、審稿人假想問題或模型自己寫的範例推定使用者已接受。若個別用語與目標期刊格式不符，遵從當次交付規範。

## 欄位的實際作用

| 欄位 | 可採做法 |
| --- | --- |
| tone | formal-concise 採正式短句，explanatory 對新量多補一層具體解釋 |
| opening | case-first 由能呈現歧義的同一例子開場，problem-first 直接界定問題 |
| overview | motivation-and-modules 在一段內連結目的、總圖及各部分的作用，definitions-first 先定義輸入輸出 |
| transition | prior-output-or-gap 用上一節的輸出或尚未解決的問題起句，direct 直接說明本節操作 |
| steps | numbered-if-referenced 為會被後文引用的步驟編號，prose 用連貫段落 |
| objective | close-training-section 在訓練節末收束各目標及更新對象，next-to-module 貼近模組說明。沒有合併目標時不另造總和 |
| formula_reference | 只選公式的引用稱法，保留原有標記與號碼 |
| method_scope | method-only 將實際規模、訓練配方及結果留在實驗章，include-setup 依原稿同章介紹設定 |
| illustrations | preserve 鎖定原圖及符號，editable-if-requested 僅在要求製圖時提供可編輯圖 |
| citations | numbered-author 在敘述中結合作者與數字引文，author-year 用作者年份制 |
| discussion | paired-evidence 先界定比較單位和範圍，確認有配對證據才描述個體轉移 |

未設定或 `inherit` 一律沿用現稿。只套用當前段落所需的欄位，不以個人偏好改寫實驗事實。

## 用兩個題材校正一次

原稿寫「接著介紹校正方法」。使用者改成「感測器的零點會隨溫度漂移，因此量測前須先校正零點。」這次改動讓上一節的問題引出下一節的操作。

以另一組已確認的事實試套。若兩份報表都有同名欄位，可將「接著說明欄位合併」改為「兩份報表均有『上午』欄。合併前須先依日期辨識各欄的歸屬。」兩個例子都給出了操作理由。若原稿未記載零點漂移或同名欄位，直接說明操作即可。

僅從樣稿讀到的偏好先列為 `example`。確認使用者接受這項銜接方式且要求記住後，才將 `transition` 設為 `prior-output-or-gap`，並依實際依據記為 `accepted-edit` 或 `explicit`。下列範例檔展示欄位格式，請勿把範例內的選擇視為使用者確認過的意見。保存後用 `show` 回讀同一專案。

## 操作

從 Skill 根目錄執行。`PROJECT` 指論文專案根目錄，`PROFILE.json` 是使用者在專案與 Skill 之外的本機設定。先依 [範例](../assets/profile.example.json) 選值，保留真正適用的欄位。

```sh
python3 scripts/preferences.py options
python3 scripts/preferences.py show --project "PROJECT"
python3 scripts/preferences.py bind --project "PROJECT" --input "PROFILE.json"
```

`show` 唯讀。未設定時回傳 `NO_PROFILE`。`bind` 依專案實際目錄的 SHA-256 值定位，寫入本機家目錄下的 `.config/paper-writing-preferences/`，不儲存明文路徑、姓名或原稿。路徑雜湊用於區分專案，無加密保密效果。重新命名或搬移專案後須重新指定。只在使用者要保存偏好時執行。更換既有設定前先核對完整差異，確定使用者要求取代才加 `--replace`。此選項取代整份設定。

不要在公開 issue、測試或圖庫放入個人設定、來源論文、截圖或批註。多人合著時，個人文風與全體共同的格式要求分開處理。
