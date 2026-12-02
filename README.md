# 平溪天燈節 LINE × Gemini 串接練習

第一階段供內部人員測試。手機傳 /ping 可以測 LINE 收發，其他文字會呼叫 Gemini 辨識語言和問題類型，再從四語測試回覆中選一句。活動資料之後才匯入。

## 一、建立測試用 LINE 官方帳號

1. 登入 https://manager.line.biz/ ，建立測試用官方帳號。到「設定 → Messaging API」啟用，選擇你有管理權限且應持有此帳號的 Provider。LINE 在綁定後不提供更換 Provider。
2. 開啟 https://developers.line.biz/console/ ，進入相同 Provider 及 Messaging API Channel。
3. Basic settings 裡複製 Channel secret。Messaging API 裡找到 Channel access token (long-lived)，按 Issue 後複製。記錄在自己的密碼管理工具。
4. 在測試帳號的回應設定中關閉與程式重複的自動回應。稍後再回來貼 Webhook URL。

## 二、取得 Gemini 金鑰

到 https://aistudio.google.com/apikey 以天燈節測試用的 Google 專案建立 API key。範例使用 gemini-3.5-flash-lite 與 Gemini REST API 的 generateContent，回傳值限制在四種語言的「打招呼／詢問資訊」標籤中。

## 三、部署到 Zeabur

1. 解壓縮。把這個資料夾裡的 app.py、bot.py、Dockerfile、requirements.txt 上傳到新的 GitHub 私有 repository **根目錄**。README.md 可一併上傳。只傳程式與設定範例，金鑰放在部署服務的變數欄。
2. 在 Zeabur 新增服務，選 GitHub，連上該 repository，選擇上傳檔案的分支。Dockerfile 已包含啟動設定。
3. 在服務的 Variables 逐筆新增 LINE_CHANNEL_SECRET、LINE_CHANNEL_ACCESS_TOKEN 與 GEMINI_API_KEY，將值貼進各自欄位。可選填 GEMINI_MODEL，預設為 gemini-3.5-flash-lite。儲存後重新部署。
4. 在 Domains／Networking 產生公開網域。瀏覽 https://你的網域/ ，預期出現 ok。
5. 回 LINE Developers 同一個 Channel 的 Messaging API 頁籤，Webhook URL 填 https://你的網域/callback ，儲存後按 Verify，看到 Success 後開啟 Use webhook。勾選重送會影響重複事件與逾載處理；此版供少量、單人測試。

## 四、手機驗收

掃 Messaging API 頁的 QR Code 加好友，傳下列訊息。

| 傳送 | 預期 |
| --- | --- |
| /ping | pong 🏮 LINE 已連線 |
| 你好 | 中文連線問候 |
| Hello! | 英文連線問候 |
| こんにちは | 日文連線問候 |
| 안녕하세요 | 韓文連線問候 |
| 十分場末班車幾點？ | 中文說明資料尚未匯入 |
| What time is the last shuttle? | 英文說明資料尚未匯入 |

只有 /ping 會直接回應；其他文字每則都會呼叫 Gemini。Google 收到的是提問的文字，不含程式另外附加的 LINE 識別碼。本機器人只處理一對一或群組送來的文字；圖片／貼圖不會收到文字回覆。

## 問題定位

- 網域回 502：到 Zeabur 查看啟動記錄。Missing environment variable 後方會列出要補的變數名稱，補好後重新部署。Dockerfile 需在 repository 根目錄。
- Verify 回 404：檢查路徑拼字與末尾，應為 /callback。
- Verify 回 403：核對 Channel secret。/callback 只接受有 LINE 簽章的 POST；直接用瀏覽器開這條路徑出現 405 屬正常。
- Verify 成功卻沒有收到 pong：確認已開 Use webhook、加入同一帳號為好友，再看記錄。LINE reply failed (401) 請核對 Channel access token。
- /ping 正常，但出現 AI 暫時無法回應：在部署記錄查 Gemini failed。400／403 檢查 key 與專案使用權限；404 核對模型名稱和可用性；429 檢查模型配額；503 稍後重試。
- 收到兩則訊息：檢查測試用官方帳號的自動回應設定。

## 五、之後接活動資料

先確認要用的知識庫平台。若採 Gemini File Search，可建立專用 store，上傳一份核定公告，等索引完成後，用一題有答案、一題資料裡沒有答案的問題測試，再將查詢加入 bot.py。記錄公告來源與生效日，舊版更新時同步查驗搜尋結果。

本版使用程序內背景工作，不保存對話、工作或重送紀錄。服務重啟可能遺失已接收的工作；公開使用前需另做可靠佇列、重送去重及尖峰測試。

官方文件：
- LINE https://developers.line.biz/en/docs/messaging-api/building-bot/
- Gemini https://ai.google.dev/api/generate-content
- Gemini File Search https://ai.google.dev/gemini-api/docs/file-search
- Zeabur https://zeabur.com/docs/en-US/deploy/methods/github-integration
