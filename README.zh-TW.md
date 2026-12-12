# social-recap

[English](README.md) | 繁體中文

social-recap 是一個 Agent Skill。你給它一個 Instagram 與 Threads 帳號，再給一段日期，例如一個月或一整年。它會把這段日期內的貼文做成一本回顧筆記本，例如月回顧或年度回顧。它也會做一張 9:16 限時動態卡片和一張 1:1 貼文卡片，讓你分享。所有處理都在你的 Mac 上執行。

<p>
  <img src="docs/sample-post-1x1.png" width="360" alt="範例帳號 @sample.recap 的 1:1 貼文卡片，有文字雲與一張照片">
  <img src="docs/sample-story-9x16.png" width="202" alt="範例帳號 @sample.recap 的 9:16 限時動態卡片">
</p>

上面的卡片是 `@sample.recap`，這是虛構的帳號。照片是 Openverse 上的 CC0 照片。

<a href="https://youtube.com/shorts/XUJleT5HuSw"><img src="https://img.youtube.com/vi/XUJleT5HuSw/oardefault.jpg" width="240" alt="在 YouTube 觀看 27 秒中文示範短片"></a>

點圖片可以在 YouTube 觀看 27 秒的中文示範短片。

實際成果：[用我自己九年貼文做成的年度回顧](https://21-breakincode.com/demos/social-recap/yearly?lang=zh)。

## 目錄

- [你會得到什麼](#你會得到什麼)
- [需求](#需求)
- [安裝](#安裝)
  - [貼給你的 agent](#貼給你的-agent)
  - [用安裝工具](#用安裝工具大多數-agent)
  - [Claude Code 外掛](#claude-code-外掛)
  - [手動安裝](#手動安裝)
- [使用](#使用)
- [隱私](#隱私)
- [開發](#開發)
- [授權](#授權)

## 你會得到什麼

```
"Recap instagram.com/nasa for November 2026"
        │
        ▼
out/social-recap/nasa_2026-11-01_2026-11-30/
├── index.html        封面：帳號、日期、貼文數
├── numbers.html      數字卡、發文時段、星期分布、文字雲
├── timeline.html     依時間排列的每則貼文，附第一張照片
└── share/
    ├── story-9x16.png
    └── post-1x1.png
```

筆記本的樣子像紙本手帳。它有方格紙、右邊的彩色索引標籤、紅色印章和用膠帶貼上的照片。

## 需求

- macOS。這個 skill 用 Apple NaturalLanguage 斷詞，用 Apple Vision 讀取限時動態畫面裡的文字。
- `python3` 和 `swift`（Xcode 命令列工具：`xcode-select --install`）。
- `playwright-cli`（`npm install -g @playwright/cli`）。它負責產生分享卡片。
- [ego lite](https://github.com/citrolabs/ego-lite) 的 `ego-browser` CLI。這個 skill 透過這個瀏覽器讀取貼文。使用前，請先在 ego lite 登入 instagram.com 和 threads.com。這個 skill 不會問你的密碼。
- 一個能載入 Agent Skills 的 agent，例如 Claude Code、Codex、pi 或 Hermes。

## 安裝

這個 skill 使用開放的 [Agent Skills](https://agentskills.io/specification) 格式。在這個格式裡，一個 skill 就是一個含有 `SKILL.md` 檔案的資料夾。這個儲存庫把 skill 放在 `skills/social-recap/`。請從下面四種方法選一種。

### 貼給你的 agent

複製下面的文字，貼給你的 agent，例如 Claude Code、Codex、pi 或 Hermes。agent 會幫你安裝，並告訴你缺少什麼。

```text
請從 https://github.com/21-BreakinCode/social-recap 安裝 social-recap Agent Skill。
1. 讀它 README 的 "Install" 章節。
2. 選一個適合我、也適合執行這段指令的 agent 的安裝方法，把 skill 安裝到我的使用者帳號。
3. 確認這台 Mac 上這些指令可以執行：python3、swift、playwright-cli、ego-browser。
   缺少的指令，請告訴我怎麼安裝。沒有我同意，不要自己安裝。
4. 告訴我 skill 現在放在哪個資料夾，以及怎麼開始使用。
```

### 用安裝工具（大多數 agent）

[`skills` CLI](https://github.com/vercel-labs/skills) 可以替 Claude Code、Codex、Cursor、OpenCode 和其他 agent 安裝這個 skill：

```sh
npx skills add 21-BreakinCode/social-recap
```

如果要安裝到你的使用者帳號，而不是只裝在目前的專案，請加上 `-g`。

### Claude Code 外掛

```text
/plugin marketplace add 21-BreakinCode/social-recap
/plugin install social-recap@social-recap
```

### 手動安裝

先 clone 儲存庫一次：

```sh
git clone https://github.com/21-BreakinCode/social-recap.git ~/src/social-recap
```

再把 skill 資料夾連結到你的 agent 讀取的資料夾：

| Agent | 指令 |
|---|---|
| Codex、pi，以及其他讀取 `~/.agents/skills/` 的 agent | `mkdir -p ~/.agents/skills && ln -s ~/src/social-recap/skills/social-recap ~/.agents/skills/social-recap` |
| Claude Code | `mkdir -p ~/.claude/skills && ln -s ~/src/social-recap/skills/social-recap ~/.claude/skills/social-recap` |
| Hermes | 把 `~/src/social-recap/skills` 加到 `~/.hermes/config.yaml` 的 `skills.external_dirs` |

之後要更新 skill，請執行 `git -C ~/src/social-recap pull`。

## 使用

把帳號連結和日期貼給你的 agent，例如：

> 幫我做 https://www.instagram.com/nasa/ 從 2026-11-01 到 2026-11-30 的回顧。

agent 接著會做這些步驟：

1. 打開帳號頁面，找出可以讀取的來源：Instagram 貼文、限時動態精選，以及同名的 Threads 帳號。
2. 問你要納入哪些來源。
3. 讀取貼文，做出筆記本，再給你看筆記本和兩張卡片。

要做年度回顧，請給這一年的第一天和最後一天，例如 `2026-01-01` 到 `2026-12-31`。我們用 `@nasa` 的 2026 年測試：skill 讀到了全年 314 篇 Instagram 貼文。Threads 到 2026-04-11 就不再給更舊的貼文，網站沒有下一頁，所以筆記本裡沒有這個日期以前的 Threads 貼文。如果 Threads 在開始日期之前就停止，agent 會告訴你它拿到的最舊貼文日期。

如果你的 Threads 名稱和 Instagram 名稱不同，請也貼上 Threads 連結，例如 `https://www.threads.com/@name`。如果你改了停用詞或外觀，可以請 agent 重新產生，不需要重新抓取。

## 隱私

- 這個 skill 讀取你已登入的 ego-browser 看得到的貼文，包含你自己的帳號，即使它是私人帳號。程式碼不會擋下別人的私人帳號；skill 的指示要求 agent 不要讀取，即使你的瀏覽器看得到。
- 抓取只會讀取。它不會按讚、追蹤、留言或發文。
- 所有分析都在你的 Mac 上執行。貼文文字和圖片不會送到翻譯服務、NLP 服務或 AI 網路服務。
- 輸出資料夾裡有帳號擁有者的照片和文字。不要把這個資料夾放進 git。發布別人帳號的筆記本之前，請先問過對方。

## 開發

commit 之前，請執行單元測試和格式檢查：

```sh
python3 -m unittest discover -s skills/social-recap/scripts -p 'test_*.py'
uvx --from skills-ref agentskills validate skills/social-recap
```

`AGENTS.md` 有 agent 修改這個儲存庫時要遵守的規則。

## 授權

程式碼使用 MIT 授權，見 `LICENSE`。`skills/social-recap/assets/fonts/` 裡的 Bricolage Grotesque 字型使用 SIL Open Font License 1.1，見 `skills/social-recap/assets/fonts/OFL.txt`。
