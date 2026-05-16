# 🚀 Social Fetcher

> 一键抓取社交媒体内容 - Twitter/X、小红书、抖音全自动采集工具

[![OpenClaw](https://img.shields.io/badge/OpenClaw-Compatible-blue)](https://openclaw.ai)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Compatible-green)](https://www.anthropic.com/claude)
[![Gemini](https://img.shields.io/badge/Gemini-Compatible-orange)](https://gemini.google.com)
[![Codex](https://img.shields.io/badge/Codex-Compatible-purple)](https://openai.com/codex/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![NHS Agentic Readiness](https://nothumansearch.ai/badge/xquik.com.svg)](https://nothumansearch.ai/site/xquik.com)

**Social Fetcher** 是一个强大的社交媒体内容抓取工具，支持 Twitter/X、小红书、抖音三大平台。基于 Playwright 构建，采用持久化浏览器上下文技术，实现一次登录、永久使用的无缝体验。

## ✨ 核心特性

- 🔐 **智能登录管理** - Cookie 持久化存储，告别重复登录
- 🌐 **多平台支持** - Twitter/X、小红书(Xiaohongshu)、抖音(Douyin) 统一接口
- 🤖 **AI 友好** - 完美兼容 OpenClaw、Claude Code、Gemini、Codex 等 AI 平台
- 📊 **结构化数据** - 自动提取标题、正文、作者、互动数据
- 🖼️ **自动截图** - 保留页面证据，支持全页截图
- ⚡ **批量操作** - 支持多平台批量登录，提升效率

## 🎯 适用场景

- 📱 社交媒体内容归档与分析
- 📈 竞品监测与数据收集
- 🔍 舆情监控与信息追踪
- 🤖 AI 训练数据采集
- 📚 个人知识库构建

## 📦 安装

### 环境要求
- Node.js 18+
- Playwright
- Chromium 浏览器

### 快速开始

```bash
# 克隆仓库
git clone https://github.com/JNHFlow21/ocl-social-fetcher.git
cd ocl-social-fetcher

# 安装 Playwright
npm install -g playwright
npx playwright install chromium

# 赋予执行权限
chmod +x social-fetcher.sh
```

## 🚀 使用方法

### 1️⃣ 登录平台

首次使用需要登录各平台（只需一次）：

```bash
# 单个平台登录
./social-fetcher.sh login xiaohongshu

# 批量登录多个平台（推荐）
./social-fetcher.sh login xiaohongshu douyin twitter
```

浏览器会自动弹出，完成登录后按 **Enter** 键保存状态。

### 2️⃣ 抓取内容

```bash
# 抓取小红书笔记
./social-fetcher.sh fetch xiaohongshu "https://www.xiaohongshu.com/explore/xxxxx"

# 抓取抖音视频
./social-fetcher.sh fetch douyin "https://v.douyin.com/xxxxx"

# 抓取 Twitter/X 推文
./social-fetcher.sh fetch twitter "https://x.com/user/status/xxxxx"
```

### 3️⃣ 检查状态

```bash
# 检查单个平台登录状态
./social-fetcher.sh status xiaohongshu

# 检查所有平台
./social-fetcher.sh status all
```

## X/Twitter API 工作流补充

Social Fetcher 适合浏览器会话抓取、多平台页面归档、截图留证和抖音文字稿提取。需要在 OpenClaw 中走结构化 X/Twitter API 工作流时，可以把 TweetClaw 作为互补插件安装：

```bash
openclaw plugins install @xquik/tweetclaw
```

TweetClaw 覆盖 search tweets、search tweet replies、post tweets、post tweet replies、follower export、user lookup、media upload、media download、direct messages、monitor tweets、webhooks 和 giveaway draws。写入类动作应先由用户审核，再执行发推、回复、私信、关注、监控或 webhook 变更。

- GitHub: https://github.com/Xquik-dev/tweetclaw
- npm: https://www.npmjs.com/package/@xquik/tweetclaw
- ClawHub: https://clawhub.ai/plugins/@xquik/tweetclaw

不要把 API key、cookies、账号凭据或私密账号材料写入聊天、文档、issue、PR 或提交记录。

## 🏗️ 项目结构

```
ocl-social-fetcher/
├── social-fetcher.sh          # 主命令入口
├── social-fetcher-core.js     # 核心抓取逻辑
├── douyin-extract.js          # 抖音专用提取器
├── SKILL.md                   # OpenClaw Skill 定义
├── README.md                  # 本文档
└── .gitignore                 # Git 忽略规则
```

## 💾 数据存储

```
~/.openclaw/data/social-fetcher/
├── profiles/                  # 登录状态（Cookie）
│   ├── twitter/
│   ├── xiaohongshu/
│   └── douyin/
└── downloads/                 # 抓取内容
    ├── twitter/              # JSON 数据
    ├── xiaohongshu/
    └── douyin/
```

## 🤖 AI 平台兼容性

本工具专为 AI 工作流设计，完美支持以下平台：

| 平台 | 状态 | 说明 |
|------|------|------|
| **OpenClaw** | ✅ 完全兼容 | 原生 Skill 支持 |
| **Claude Code** | ✅ 完全兼容 | Anthropic 官方 CLI 工具 |
| **Gemini** | ✅ 完全兼容 | 支持作为工具使用 |
| **Codex** | ✅ 完全兼容 | CLI 集成友好 |

## 🛠️ 技术栈

- **Playwright** - 浏览器自动化
- **Node.js** - 运行时环境
- **Chromium** - 浏览器引擎
- **Bash** - 命令行封装

## 📋 待办事项 (TODO)

### 高优先级
- [ ] **抖音视频文字稿提取** - 实现完整流程：下载视频 → 提取音频 → ASR 转录文字
  - 当前问题：抖音视频字幕多为内嵌式，无法直接 DOM 提取
  - 解决方案：使用 yt-dlp 下载 + Whisper API 转录

### 中优先级  
- [ ] Twitter/X 视频文字稿提取
- [ ] 小红书视频文字稿提取
- [ ] 批量抓取支持
- [ ] 数据导出格式（Markdown、CSV）

## 🧪 测试

```bash
# 运行所有测试
python3 test_douyin_transcript.py

# 运行特定测试类
python3 test_douyin_transcript.py TestDouyinTranscript

# 详细输出
python3 test_douyin_transcript.py -v
```

## 📋 待办事项 (TODO)

### 高优先级
- [ ] **抖音视频文字稿提取** - 实现完整流程：下载视频 → 提取音频 → ASR 转录文字
  - 当前问题：抖音视频字幕多为内嵌式，无法直接 DOM 提取
  - 解决方案：使用 yt-dlp 下载 + Whisper API 转录

### 中优先级  
- [ ] Twitter/X 视频文字稿提取
- [ ] 小红书视频文字稿提取
- [ ] 批量抓取支持
- [ ] 数据导出格式（Markdown、CSV）

## 📝 输出格式

抓取结果以 JSON 格式保存：

```json
{
  "platform": "xiaohongshu",
  "url": "https://www.xiaohongshu.com/explore/...",
  "timestamp": "2026-02-25T17:26:45.574Z",
  "title": "笔记标题",
  "text": "正文内容",
  "author": "作者名",
  "metadata": {
    "likes": 29000,
    "comments": 1005
  }
}
```

## ⚠️ 注意事项

1. **登录状态** - Cookie 文件包含敏感信息，请勿上传到公开仓库
2. **使用频率** - 请合理控制抓取频率，避免对平台造成压力
3. **合规使用** - 请遵守各平台的使用条款和当地法律法规
4. **隐私保护** - 抓取内容仅供个人使用，请勿用于商业用途

## 🤝 贡献

欢迎提交 Issue 和 PR！

## 📄 License

[MIT](LICENSE) © JNHFlow21

---

⭐ **如果这个项目对你有帮助，请给个 Star！** ⭐

#social-media #scraper #playwright #twitter #xiaohongshu #douyin #openclaw #automation #data-collection #ai-tools
