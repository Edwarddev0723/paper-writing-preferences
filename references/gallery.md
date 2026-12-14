# 用同一個例子安排八種圖

下列皆為原創教學示例。每一張只解釋一個問題，不要求同一篇論文使用全部圖。依手稿的資訊結構選圖，將範例、模組、公式與條件一併替換。不要將教學假設當成使用者的實驗。

各圖有 85、150、178 mm 三個實際寬度。單欄版重新分行或改為上下排列，文字採 8、9、10 pt。選最接近且不超過正文可用寬度的版本，檢查字型替代與下標。舊有 [表頭](../assets/header-alignment.svg) 與 [雙分支](../assets/overview-detail.svg) 圖只適合 178 mm 全寬，勿直接縮為單欄。

## 1　問題示意

兩組室溫的第三次讀值均為 24 °C，先前的變化方向卻相反。

![問題示意](../assets/gallery/01-pair-178mm.svg)

**圖說**　相同末次讀值下的兩組室溫序列。圓點為前三次輸入，空心菱形為下一次觀測。

甲的室溫由 22 °C 升至 24 °C，乙則由 26 °C 降至 24 °C。僅以第三次讀值作為輸入，無法區分這兩段歷程。兩個例子只能展示輸入差異，預測能力須另行比較。

[85 mm](../assets/gallery/01-pair-85mm.svg) · [150 mm](../assets/gallery/01-pair-150mm.svg) · [178 mm](../assets/gallery/01-pair-178mm.svg)

## 2　總架構

為同時保留目前室溫與近期變化，將前三次等間隔讀值分成兩條路徑。

![總架構](../assets/gallery/02-overview-178mm.svg)

**圖說**　室溫變化的預測架構。一路保留第三次讀值，另一路由差分模組 D 計算兩段溫差。

將末次讀值與兩段溫差依序串接為 z，輸入邏輯斯迴歸模型，得到升溫機率 p。例甲的 z 為 (24, +1, +1)。

[85 mm](../assets/gallery/02-overview-85mm.svg) · [150 mm](../assets/gallery/02-overview-150mm.svg) · [178 mm](../assets/gallery/02-overview-178mm.svg)

## 3　局部模組

差分模組 D 將三次室溫讀值轉為兩段相鄰溫差。

![局部模組](../assets/gallery/03-module-178mm.svg)

**圖說**　差分模組的兩項運算。（a）例甲的室溫連續上升。（b）例乙的室溫連續下降。

每段溫差以後一次讀值減去前一次讀值。兩例依序得到 (+1, +1) 與 (−1, −1)，再與各自的第三次讀值串接。

[85 mm](../assets/gallery/03-module-85mm.svg) · [150 mm](../assets/gallery/03-module-150mm.svg) · [178 mm](../assets/gallery/03-module-178mm.svg)

## 4　訓練與推論

預測所需的前三次讀值在兩個階段皆可取得，下一次觀測則用於建構監督訊號。

![訓練與推論](../assets/gallery/04-train-infer-178mm.svg)

**圖說**　訓練與推論流程。實線為資料流，虛線為標註路徑。

訓練時，由預測機率 p 與標註 y 計算損失 L，僅更新權重 w 與偏差 b。推論時固定這兩項參數，輸出 p。

[85 mm](../assets/gallery/04-train-infer-85mm.svg) · [150 mm](../assets/gallery/04-train-infer-150mm.svg) · [178 mm](../assets/gallery/04-train-infer-178mm.svg)

## 5　基準與新方法

固定兩組原始序列，比較兩種方法實際提供給分類器的資訊。

![基準與新方法](../assets/gallery/05-baseline-178mm.svg)

**圖說**　基準與完整方法的輸入表示。（a）僅保留末次室溫。（b）另加入兩段溫差。

基準方法對兩例的輸入相同。加入溫差後，兩例的表示不同。兩例是否會得到不同機率，仍取決於模型參數。

[85 mm](../assets/gallery/05-baseline-85mm.svg) · [150 mm](../assets/gallery/05-baseline-150mm.svg) · [178 mm](../assets/gallery/05-baseline-178mm.svg)

## 6　多階段時序

以例甲說明預測與事後核對的時間順序。

![多階段時序](../assets/gallery/06-stages-178mm.svg)

**圖說**　讀值累積、產生預測與事後核對的先後關係。

取得第三次讀值後即以固定參數計算並保存 p。第四次讀值為 25 °C，高於 24 °C，故事後標註為升溫。第四次讀值不進入預測路徑。

[85 mm](../assets/gallery/06-stages-85mm.svg) · [150 mm](../assets/gallery/06-stages-150mm.svg) · [178 mm](../assets/gallery/06-stages-178mm.svg)

## 7　損失與監督

將下一次室溫高於本次室溫的事件記為 y = 1，持平或下降則記為 y = 0。

![損失與監督](../assets/gallery/07-loss-178mm.svg)

**圖說**　二元交叉熵的預測與標註來源。虛線標示標註輸入。

對於升溫的例甲，損失為 −log p。對於未升溫的例乙，損失為 −log(1 − p)。兩式中的 p 分別由各自的前三次讀值計算。

[85 mm](../assets/gallery/07-loss-85mm.svg) · [150 mm](../assets/gallery/07-loss-150mm.svg) · [178 mm](../assets/gallery/07-loss-178mm.svg)

## 8　消融比較

為檢查兩段溫差各自提供的資訊，在相同資料切分與評估方式下逐項移除輸入。

![消融比較](../assets/gallery/08-ablation-178mm.svg)

**圖說**　不同輸入組合的消融設計。實心圓表示保留，短線表示移除。

各組分別重新訓練。完整方法與單項移除組的比較，可檢查保留另一段溫差時的差異。僅保留第三次讀值的基準組則同時移除兩段溫差。

[85 mm](../assets/gallery/08-ablation-85mm.svg) · [150 mm](../assets/gallery/08-ablation-150mm.svg) · [178 mm](../assets/gallery/08-ablation-178mm.svg)

## 重建圖稿

```sh
python3 scripts/render_gallery.py --output-dir "$HOME/paper-figure-examples" --figure 03-module --width 85
python3 scripts/render_gallery.py --check
```

檔案可用向量編輯器編修。若需批次重排，先複製生成器及[配色設定](../assets/gallery/paper-palette.yaml)，保留相對路徑。重建後檢查實際輸出尺寸、灰階圖、箭頭端點、符號與文字。`--check` 僅驗證生成結果能否重建。
