# 從研究筆記到方法章｜兩組室溫同為 24 °C，差別在哪裡？

[English](../from-notes.md)

This worked example turns rough notes into a Traditional Chinese methods section with two figures and a calculation. All data are synthetic. The two sequences yield different model inputs, but the example provides no evidence of better predictions.

## Before｜合成案例的粗筆記

> 等間隔量三次。甲（A）22、23、24 °C，乙（B）26、25、24 °C。最後都是 24，一個往上、一個往下。想預測下一次會不會升溫。
>
> 留第三筆，再把前後兩段溫差接上去，丟進邏輯斯迴歸。第四筆比第三筆高就標 1，其餘標 0。訓練用二元交叉熵，只調 w、b。加了溫差應該更準？還沒做比較。

## 貼給 Skill 的提示

在儲存庫根目錄開啟對話，將上面的筆記貼在這段提示後方。

```text
$paper-writing-preferences 請把下方筆記改寫成繁體中文論文的方法小節。
沿用 assets/gallery/ 的 02-overview-178mm.svg 和 04-train-infer-178mm.svg。
先用甲、乙引出問題，再接總圖、圖說、公式和代入算例。第二張圖要交代
哪些資料在預測時可取得、標註如何產生，以及哪些參數會更新。
用 examples/evidence/observations.csv 核對數字。尚未做的比較留在稿外。
```

## After｜方法章示範

### 室溫變化的表示

例甲的室溫由 22 °C 逐次升至 24 °C，例乙則由 26 °C 逐次降至 24 °C。僅憑第三次讀值，無法區分兩例的變化方向。為預測下一次室溫是否上升，圖 1 所示的模型同時保留第三次讀值與前兩段溫差。

<picture>
  <source media="(max-width: 560px)" srcset="../../assets/gallery/02-overview-85mm.svg">
  <img src="../../assets/gallery/02-overview-178mm.svg" width="100%" alt="例甲的三次讀值分為兩路，一路保留第三次讀值，另一路計算兩段溫差，再串接為邏輯斯迴歸的輸入。">
</picture>

**圖 1　室溫變化的預測架構。** 上方分支保留本次室溫 $x_3$，下方分支由差分模組 $D$ 計算相鄰讀值的溫差。圖中以例甲示範，室溫與溫差的單位均為 °C。

令 $x=(x_1,x_2,x_3)$ 為按時間排列的三次等間隔讀值。每段溫差以後一次讀值減去前一次讀值，故正值表示升溫，負值表示降溫。差分模組的輸出為

$$
d = D(x) = (d_1,d_2) = (x_2-x_1,\ x_3-x_2).
$$

將第三次讀值與兩段溫差依序串接為 $z=(x_3,d_1,d_2)$。分別代入例甲（A）與例乙（B）的讀值可得

$$
z_A = (24,\ 23-22,\ 24-23) = (24,+1,+1),
$$

$$
z_B = (24,\ 25-26,\ 24-25) = (24,-1,-1).
$$

兩例的末次室溫均為 24 °C，加入兩段相鄰溫差後，兩例的輸入表示不同。邏輯斯迴歸以權重 $w$ 與偏差 $b$ 計算下一次升溫的機率 $p$。

$$
p = \sigma(w^\top z+b), \qquad \sigma(t) = \frac{1}{1+e^{-t}}.
$$

若兩段溫差的權重均為零，模型只依第三次讀值預測，兩例便會得到相同的升溫機率。

### 訓練與推論

取得第三次讀值時，模型即可計算 $p$。第四次讀值 $x_4$ 用於事後判定是否升溫。如圖 2 所示，兩個階段使用相同的差分與串接運算，只有訓練階段需要標註。

<picture>
  <source media="(max-width: 560px)" srcset="../../assets/gallery/04-train-infer-85mm.svg">
  <img src="../../assets/gallery/04-train-infer-178mm.svg" width="100%" alt="訓練時由預測機率與標註計算損失，推論時固定模型參數並輸出升溫機率。">
</picture>

**圖 2　升溫預測的訓練與推論流程。**兩階段均以前三次讀值 $x$ 預測升溫機率 $p$。（a）訓練標註取決於第四次與第三次讀值的比較。升溫時標記為 $y=1$，持平或下降時標記為 $y=0$。模型依 $p$ 與 $y$ 計算損失 $L$，僅更新 $w$ 與 $b$。（b）推論時固定參數，無須第四次讀值。實線表示資料流，虛線表示標註路徑。

單筆樣本的二元交叉熵為

$$
L = -y\log p - (1-y)\log(1-p).
$$

例如，第四次與第三次讀值相等時，該筆樣本的損失為 $-\log(1-p)$。推論時僅使用前三次讀值，無須等待第四次觀測。

## 稿外核對｜證據支持到哪裡？

[合成資料](../evidence/observations.csv)第 2、3 行可重算兩組溫差。[證據表](../evidence/map.json)的 `C-01` 將這兩行對應至[示例文稿](../evidence/draft.md)第 3 行，僅支持兩例的輸入表示不同。資料未提供第四次讀值、模型參數或預測結果，無法據此判斷哪一例的升溫機率較高。

若要檢驗前兩次讀值是否有助於預測，可比較僅使用第三次讀值的模型與使用全部三項特徵的模型，固定資料切分、訓練程序、測試樣本與判定規則。若要單獨檢驗表示方式的影響，則應比較三次原始讀值與「第三次讀值加兩段溫差」。兩種表示保留相同的歷史資訊。這兩項比較均尚未執行。

從儲存庫根目錄執行下列檢查。

```sh
python3 scripts/check_evidence.py examples/evidence/map.json
python3 scripts/render_gallery.py --lang zh-TW --check --figure 02-overview --width 178
python3 scripts/render_gallery.py --lang zh-TW --check --figure 04-train-infer --width 178
```

`LINKS_INTACT` 表示證據表中的核對狀態、引文位置與檔案雜湊符合要求。檢查範圍限於表內記錄，語意仍須人工核對。後兩項各比對一張 SVG 的重建內容。其他欄寬與圖說見[英文圖庫](../../references/gallery.md)。
