<p align="center">
  <img src="docs/logo.jpg" alt="TrendPulse-CLI Logo" width="120" height="120">
</p>

<h1 align="center">TrendPulse-CLI</h1>

<p align="center">
  <strong>輕量級終端多源趨勢聚合與智慧研究引擎</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/trendpulse-cli/releases"><img src="https://img.shields.io/github/v/release/gitstq/trendpulse-cli?style=flat-square" alt="Release"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/blob/main/LICENSE"><img src="https://img.shields.io/github/license/gitstq/trendpulse-cli?style=flat-square" alt="License"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/stargazers"><img src="https://img.shields.io/github/stars/gitstq/trendpulse-cli?style=flat-square" alt="Stars"></a>
  <img src="https://img.shields.io/badge/Python-3.9+-blue?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/零API_Key-9大數據源-green?style=flat-square" alt="Zero API Keys">
</p>

<p align="center">
  <a href="README.md">English</a> |
  <a href="README.zh-CN.md">简体中文</a> |
  <strong>繁體中文</strong>
</p>

---

## 專案介紹

TrendPulse-CLI 是一款輕量級獨立終端工具，能夠從 **9 大主流平台** — GitHub Trending、Hacker News、Reddit、Product Hunt、知乎、微博、B站、TechCrunch、DEV.to — 聚合熱門內容，生成統一的研究報告。

**零 API Key，開箱即用。** 安裝後直接運行，無需任何配置。

靈感來源於對統一趨勢研究工具的需求——連接英文和中文技術社群，TrendPulse-CLI 讓你瞬間掌握全球開發者生態的熱門動態。

## 核心特性

- **9 大數據源** — GitHub Trending、Hacker News、Reddit、Product Hunt、知乎、微博、B站、TechCrunch、DEV.to
- **零 API Key** — 核心數據源無需任何配置即可使用
- **中文平台原生支援** — 深度整合知乎熱榜、微博熱搜、B站熱門影片
- **多格式輸出** — 終端 Rich、Markdown、JSON、自包含 HTML（暗色模式）
- **本地 LLM 摘要** — 可選 Ollama 整合，AI 驅動的智慧摘要
- **HTTP 快取** — 智慧快取機制，可配置 TTL，減少重複請求
- **代理支援** — 內建代理配置，適配網路受限環境
- **並行抓取** — 多執行緒並行獲取，快速返回結果
- **自動去重** — 基於 URL 的跨源自動去重
- **極致輕量** — 僅 2 個依賴：`requests` 和 `beautifulsoup4`

## 快速開始

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli

# 安裝依賴
pip install -r requirements.txt

# 或安裝為套件
pip install .
```

### 基本用法

```bash
# 查看所有熱門內容
trendpulse trend

# 查看指定數據源
trendpulse trend --sources github hn reddit

# 深度研究某個主題
trendpulse research "AI 工具"

# 带 AI 摘要的研究（需要 Ollama）
trendpulse research "大型語言模型" --summarize

# 儲存為 HTML 報告
trendpulse research "Rust 程式設計" --format html --output report.html

# 儲存為 Markdown
trendpulse research "WebAssembly" --format markdown --output report.md

# 儲存為 JSON
trendpulse research "邊緣運算" --format json --output report.json
```

### 可用命令

| 命令 | 說明 |
|------|------|
| `trendpulse trend` | 獲取並展示熱門內容 |
| `trendpulse research <主題>` | 深度研究某個主題 |
| `trendpulse sources` | 列出可用數據源 |
| `trendpulse config --show` | 查看當前配置 |
| `trendpulse config --format markdown` | 設定預設輸出格式 |
| `trendpulse config --language zh-TW` | 設定輸出語言 |
| `trendpulse config --proxy http://127.0.0.1:7890` | 設定 HTTP 代理 |
| `trendpulse config --model qwen2` | 啟用 Ollama 並指定模型 |

## 數據源

| 數據源 | 語言 | 需要 API Key | 說明 |
|--------|------|:---:|------|
| GitHub Trending | 英文 | 否 | 按語言/時間排序的熱門倉庫 |
| Hacker News | 英文 | 否 | HN 頂部/最新/最佳故事 |
| Reddit | 英文 | 否 | 技術子版塊熱門帖子 |
| Product Hunt | 英文 | 否 | 熱門新產品 |
| 知乎 | 中文 | 否 | 知乎熱榜話題 |
| 微博 | 中文 | 否 | 微博熱搜趨勢 |
| B站 | 中文 | 否 | B站熱門影片 |
| TechCrunch | 英文 | 否 | 最新科技行業新聞 |
| DEV.to | 英文 | 否 | 開發者社群熱門文章 |

## 配置說明

配置檔案儲存在 `~/.config/trendpulse/config.json`。

```bash
# 查看當前配置
trendpulse config --show

# 設定輸出格式
trendpulse config --format html

# 設定語言
trendpulse config --language zh-TW

# 啟用/停用數據源
trendpulse config --enable github hackernews zhihu
trendpulse config --disable reddit producthunt

# 設定代理（適用於網路受限環境）
trendpulse config --proxy http://127.0.0.1:7890

# 啟用 Ollama 摘要
trendpulse config --model llama3
trendpulse config --ollama-url http://localhost:11434

# 重置為預設配置
trendpulse config --reset
```

## Ollama 整合

如需 AI 驅動的智慧摘要，請安裝 [Ollama](https://ollama.ai) 並運行支援的模型：

```bash
# 安裝並運行模型
ollama pull llama3
ollama serve

# 在 TrendPulse 中使用
trendpulse research "AI Agent" --summarize --model llama3
```

## 設計思路

- **零摩擦** — 安裝即可使用，無需任何 API Key
- **雙語橋接** — 連接英文和中文技術社群
- **可擴展** — 外掛式架構，輕鬆新增數據源
- **隱私優先** — 所有處理在本地完成；Ollama 在你的機器上運行
- **離線友好** — 快取結果即使無網路也可查看

## 專案結構

```
trendpulse-cli/
├── src/trendpulse/
│   ├── __init__.py          # 套件初始化與導出
│   ├── cli.py               # CLI 入口與參數解析
│   ├── core/
│   │   ├── models.py        # 資料模型（TrendItem, ResearchReport）
│   │   ├── config.py         # 配置管理
│   │   ├── client.py         # HTTP 客戶端（含快取）
│   │   ├── aggregator.py     # 多源聚合引擎
│   │   └── ollama.py         # 本地 LLM 整合
│   ├── sources/
│   │   ├── base.py           # 數據源抽象基類
│   │   ├── github.py         # GitHub Trending
│   │   ├── hackernews.py     # Hacker News
│   │   ├── reddit.py         # Reddit
│   │   ├── producthunt.py    # Product Hunt
│   │   ├── zhihu.py          # 知乎
│   │   ├── weibo.py          # 微博
│   │   ├── bilibili.py       # B站
│   │   ├── techcrunch.py     # TechCrunch
│   │   └── devto.py          # DEV.to
│   └── formatters/
│       ├── rich_formatter.py  # 終端輸出
│       ├── markdown_formatter.py  # Markdown 輸出
│       ├── json_formatter.py  # JSON 輸出
│       └── html_formatter.py  # HTML 報告輸出
├── tests/                    # 單元測試
├── scripts/                  # 工具腳本
├── docs/                     # 文檔與 Logo
├── pyproject.toml            # 專案元資料
├── requirements.txt          # 依賴
└── LICENSE                   # MIT 協議
```

## 開發指南

```bash
# 克隆並設置
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 運行測試
python -m pytest tests/ -v

# 運行快速驗證
python scripts/quickstart.py

# 開發模式
PYTHONPATH=src python -m trendpulse.cli trend
```

## 迭代規劃

- [ ] 更多中文平台（小紅書、抖音、微信公眾號）
- [ ] 韓語/日語平台支援
- [ SQLite 趨勢歷史與對比分析
- [ ] 關注列表與定時監控
- [ ] 互動式 TUI 模式
- [ ] 匯出到 Notion/Obsidian
- [ ] Docker 容器部署
- [ ] Web 儀表板介面

## 貢獻指南

歡迎貢獻！請閱讀 [貢獻指南](CONTRIBUTING.md) 了解詳情。

## 開源協議

本專案基於 MIT 協議開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<p align="center">
  <sub>用 Python 構建。由開放資料驅動。</sub>
</p>
