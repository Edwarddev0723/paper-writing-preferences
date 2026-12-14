# 主張與證據的最小範例

[示例文稿](draft.md)及[合成觀測](observations.csv)僅用來示範記錄方式。由儲存庫根目錄執行 `python3 scripts/check_evidence.py examples/evidence/map.json`。要在自己的專案沿用，請將[工作表](map.json)複製到與稿件共用的本機資料夾，置於版本控制之外。

| 欄位 | 內容 |
| --- | --- |
| id | 唯一識別碼，大寫英文字母加連字號與數字 |
| draft | 待查原句，記錄相對檔名、從 1 起算的行號、行內原文及整檔 SHA-256 |
| sources | 與 draft 同格式的本機文字依據，可多筆。若原件是 PDF，可指向已獲授權的本機筆記，筆記內記下原本的版本、頁碼與表號。工具只讀筆記 |
| scope | 這項主張在哪種條件與比較單位下成立 |
| countercheck | 可能推翻或限制主張的條件，以及核對結果 |
| state | reviewed 為作者已核對，partial 為部分支持，contradicted 為相反，pending 為待查 |

`LINKS_INTACT` 表示所有列標示已核對且指向的文字及檔案雜湊相符。原稿與來源指向完全相同的檔案、行號與原句時，工具要求複核。即使位置不同仍須人工核對語意。若材料尚缺，用 `pending` 與空的 `sources`，不可編出來源。檔案更新後先查差異，再於重新核對受影響的句子後更新雜湊。工具不修改紀錄。

只接受表格所在目錄內的 UTF-8 文字來源，每檔最多 8 MiB。可用 `python3 -c "import hashlib, pathlib, sys; print(hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest())" FILE` 計算檔案雜湊。
