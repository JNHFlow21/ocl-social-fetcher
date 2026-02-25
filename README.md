# Social Fetcher

统一抓取社交媒体内容（Twitter/X、小红书、抖音）。使用 Playwright + 持久化浏览器上下文，支持登录状态保存，一次登录后重复抓取。

## 特点

- ✅ **多平台支持**: Twitter/X、小红书、抖音
- ✅ **登录状态持久化**: 一次登录，永久使用
- ✅ **智能内容提取**: 自动提取正文、作者、截图
- ✅ **统一存储**: 所有数据按平台分类存储

## 安装

```bash
# 克隆仓库
git clone https://github.com/jerrys/ocl-social-fetcher.git

# 安装依赖
npm install -g playwright
npx playwright install chromium
```

## 使用方法

### 1. 首次使用 - 登录各平台

```bash
# 单个平台登录
./social-fetcher.sh login xiaohongshu

# 批量登录多个平台（推荐）
./social-fetcher.sh login xiaohongshu douyin twitter
```

浏览器会弹出，**手动登录**各平台后，按 Enter 键保存状态。

### 2. 抓取内容

```bash
# 抓取小红书笔记
./social-fetcher.sh fetch xiaohongshu https://www.xiaohongshu.com/explore/xxxxx

# 抓取抖音视频
./social-fetcher.sh fetch douyin https://v.douyin.com/xxxxx

# 抓取 Twitter/X 推文
./social-fetcher.sh fetch twitter https://x.com/user/status/xxxxx
```

### 3. 检查登录状态

```bash
# 检查单个平台
./social-fetcher.sh status xiaohongshu

# 检查所有平台
./social-fetcher.sh status all
```

## 数据存储

```
~/.openclaw/data/social-fetcher/
├── profiles/           # 登录状态
│   ├── twitter/
│   ├── xiaohongshu/
│   └── douyin/
└── downloads/          # 抓取内容
    ├── twitter/
    ├── xiaohongshu/
    └── douyin/
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `social-fetcher.sh` | 主脚本，命令行入口 |
| `social-fetcher-core.js` | 核心逻辑，支持登录和抓取 |
| `douyin-extract.js` | 抖音专用文案提取器 |
| `SKILL.md` | OpenClaw Skill 文档 |

## 依赖

- Node.js 18+
- Playwright
- Chromium

## License

MIT
