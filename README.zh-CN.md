<p align="center">
  <img src="docs/logo.jpg" alt="TrendPulse-CLI Logo" width="120" height="120">
</p>

<h1 align="center">TrendPulse-CLI</h1>

<p align="center">
  <strong>轻量级终端多源趋势聚合与智能研究引擎</strong>
</p>

<p align="center">
  <a href="https://github.com/gitstq/trendpulse-cli/releases"><img src="https://img.shields.io/github/v/release/gitstq/trendpulse-cli?style=flat-square" alt="Release"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/blob/main/LICENSE"><img src="https://img.shields.io/github/license/gitstq/trendpulse-cli?style=flat-square" alt="License"></a>
  <a href="https://github.com/gitstq/trendpulse-cli/stargazers"><img src="https://img.shields.io/github/stars/gitstq/trendpulse-cli?style=flat-square" alt="Stars"></a>
  <img src="https://img.shields.io/badge/Python-3.9+-blue?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/零API_Key-9大数据源-green?style=flat-square" alt="Zero API Keys">
</p>

<p align="center">
  <a href="README.md">English</a> |
  <strong>简体中文</strong> |
  <a href="README.zh-TW.md">繁體中文</a>
</p>

---

## 项目介绍

TrendPulse-CLI 是一款轻量级独立终端工具，能够从 **9 大主流平台** — GitHub Trending、Hacker News、Reddit、Product Hunt、知乎、微博、B站、TechCrunch、DEV.to — 聚合热门内容，生成统一的研究报告。

**零 API Key，开箱即用。** 安装后直接运行，无需任何配置。

灵感来源于对统一趋势研究工具的需求——连接英文和中文技术社区，TrendPulse-CLI 让你瞬间掌握全球开发者生态的热门动态。

## 核心特性

- **9 大数据源** — GitHub Trending、Hacker News、Reddit、Product Hunt、知乎、微博、B站、TechCrunch、DEV.to
- **零 API Key** — 核心数据源无需任何配置即可使用
- **中文平台原生支持** — 深度集成知乎热榜、微博热搜、B站热门视频
- **多格式输出** — 终端 Rich、Markdown、JSON、自包含 HTML（暗色模式）
- **本地 LLM 摘要** — 可选 Ollama 集成，AI 驱动的智能摘要
- **HTTP 缓存** — 智能缓存机制，可配置 TTL，减少重复请求
- **代理支持** — 内置代理配置，适配网络受限环境
- **并发抓取** — 多线程并发获取，快速返回结果
- **自动去重** — 基于 URL 的跨源自动去重
- **极致轻量** — 仅 2 个依赖：`requests` 和 `beautifulsoup4`

## 快速开始

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli

# 安装依赖
pip install -r requirements.txt

# 或安装为包
pip install .
```

### 基本用法

```bash
# 查看所有热门内容
trendpulse trend

# 查看指定数据源
trendpulse trend --sources github hn reddit

# 深度研究某个主题
trendpulse research "AI 工具"

# 带 AI 摘要的研究（需要 Ollama）
trendpulse research "大语言模型" --summarize

# 保存为 HTML 报告
trendpulse research "Rust 编程" --format html --output report.html

# 保存为 Markdown
trendpulse research "WebAssembly" --format markdown --output report.md

# 保存为 JSON
trendpulse research "边缘计算" --format json --output report.json
```

### 可用命令

| 命令 | 说明 |
|------|------|
| `trendpulse trend` | 获取并展示热门内容 |
| `trendpulse research <主题>` | 深度研究某个主题 |
| `trendpulse sources` | 列出可用数据源 |
| `trendpulse config --show` | 查看当前配置 |
| `trendpulse config --format markdown` | 设置默认输出格式 |
| `trendpulse config --language zh-CN` | 设置输出语言 |
| `trendpulse config --proxy http://127.0.0.1:7890` | 设置 HTTP 代理 |
| `trendpulse config --model qwen2` | 启用 Ollama 并指定模型 |

## 数据源

| 数据源 | 语言 | 需要 API Key | 说明 |
|--------|------|:---:|------|
| GitHub Trending | 英文 | 否 | 按语言/时间排序的热门仓库 |
| Hacker News | 英文 | 否 | HN 顶部/最新/最佳故事 |
| Reddit | 英文 | 否 | 技术子版块热门帖子 |
| Product Hunt | 英文 | 否 | 热门新产品 |
| 知乎 | 中文 | 否 | 知乎热榜话题 |
| 微博 | 中文 | 否 | 微博热搜趋势 |
| B站 | 中文 | 否 | B站热门视频 |
| TechCrunch | 英文 | 否 | 最新科技行业新闻 |
| DEV.to | 英文 | 否 | 开发者社区热门文章 |

## 配置说明

配置文件存储在 `~/.config/trendpulse/config.json`。

```bash
# 查看当前配置
trendpulse config --show

# 设置输出格式
trendpulse config --format html

# 设置语言
trendpulse config --language zh-CN

# 启用/禁用数据源
trendpulse config --enable github hackernews zhihu
trendpulse config --disable reddit producthunt

# 设置代理（适用于网络受限环境）
trendpulse config --proxy http://127.0.0.1:7890

# 启用 Ollama 摘要
trendpulse config --model llama3
trendpulse config --ollama-url http://localhost:11434

# 重置为默认配置
trendpulse config --reset
```

## Ollama 集成

如需 AI 驱动的智能摘要，请安装 [Ollama](https://ollama.ai) 并运行支持的模型：

```bash
# 安装并运行模型
ollama pull llama3
ollama serve

# 在 TrendPulse 中使用
trendpulse research "AI Agent" --summarize --model llama3
```

## 设计思路

- **零摩擦** — 安装即可使用，无需任何 API Key
- **双语桥接** — 连接英文和中文技术社区
- **可扩展** — 插件式架构，轻松添加新数据源
- **隐私优先** — 所有处理在本地完成；Ollama 在你的机器上运行
- **离线友好** — 缓存结果即使无网络也可查看

## 项目结构

```
trendpulse-cli/
├── src/trendpulse/
│   ├── __init__.py          # 包初始化与导出
│   ├── cli.py               # CLI 入口与参数解析
│   ├── core/
│   │   ├── models.py        # 数据模型（TrendItem, ResearchReport）
│   │   ├── config.py         # 配置管理
│   │   ├── client.py         # HTTP 客户端（含缓存）
│   │   ├── aggregator.py     # 多源聚合引擎
│   │   └── ollama.py         # 本地 LLM 集成
│   ├── sources/
│   │   ├── base.py           # 数据源抽象基类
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
│       ├── rich_formatter.py  # 终端输出
│       ├── markdown_formatter.py  # Markdown 输出
│       ├── json_formatter.py  # JSON 输出
│       └── html_formatter.py  # HTML 报告输出
├── tests/                    # 单元测试
├── scripts/                  # 工具脚本
├── docs/                     # 文档与 Logo
├── pyproject.toml            # 项目元数据
├── requirements.txt          # 依赖
└── LICENSE                   # MIT 协议
```

## 开发指南

```bash
# 克隆并设置
git clone https://github.com/gitstq/trendpulse-cli.git
cd trendpulse-cli
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 运行测试
python -m pytest tests/ -v

# 运行快速验证
python scripts/quickstart.py

# 开发模式
PYTHONPATH=src python -m trendpulse.cli trend
```

## 迭代规划

- [ ] 更多中文平台（小红书、抖音、微信公众号）
- [ ] 韩语/日语平台支持
- [ ] SQLite 趋势历史与对比分析
- [ ] 关注列表与定时监控
- [ ] 交互式 TUI 模式
- [ ] 导出到 Notion/Obsidian
- [ ] Docker 容器部署
- [ ] Web 仪表盘界面

## 贡献指南

欢迎贡献！请阅读 [贡献指南](CONTRIBUTING.md) 了解详情。

## 开源协议

本项目基于 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  <sub>用 Python 构建。由开放数据驱动。</sub>
</p>
