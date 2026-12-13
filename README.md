# 智绘校园（ZhiHui Campus Studio）

> 面向高校网络文化与思政科普的 **AI 漫剧与微视频自动化创作工坊**  
> 第九届全国大学生网络文化节 · **数智新技艺（AI创作工具应用）** 赛道原创作品

![智绘校园主工作台（墨韵玄黑主题 · 《声纹迷局》）](docs/screenshots/studio_dark_anti_fraud.png)

## 一、项目定位与核心特性

**智绘校园（ZhiHui Campus Studio）** 是一款 100% 原创、零第三方商业 IP、开箱即用的高校全栈 AI 漫剧自动化创作工坊，助力高校师生与校园融媒体团队将正能量校园主题（反诈防骗、校史强国印记、齐鲁优秀传统文化、纪念红军长征胜利 90 周年等）一键转化为具备东方美学质感的 **纯代码 SVG 矢量动效漫剧**，并导出真实可用的 **1080p MP4 成片、SRT 字幕、分镜台本与 AI 合规留痕档案**。

### 核心亮点

1. **四大高校网络育人精品专题预设（开箱即用）**
   | 专题编号 | 作品名称 | 对应高校网络育人主题 | 默认视觉美学 | 分镜幕数 |
   | --- | --- | --- | --- | --- |
   | `anti-fraud` | 《声纹迷局》 | 校园 AI 换脸 / 拟声防诈骗科普（网络安全宣传） | 赛博反诈警示 | 7 幕 |
   | `quyuan-history` | 《杏坛星火》 | 曲园校史里的强国印记（校史里的强国印记） | 新国潮漫剧 | 7 幕 |
   | `qilu-culture` | 《礼乐新生》 | 齐鲁儒韵与中华优秀传统文化（讲好中国故事） | 水墨长卷 | 7 幕 |
   | `long-march-90` | 《九秩长征路》 | 纪念红军长征胜利 90 周年（长征胜利 90 周年） | 东方木刻版画 | 7 幕 |

2. **透明可审计的三阶段多智能体创作管线**
   - **Stage 1 · 网信合规与主题导向审核 Agent**：正向导向核验、自动过滤商业广告/代写与第三方商业 IP，强制启用 AI 标识。
   - **Stage 2 · 电影级分镜与视觉导演 Agent**：支持任意国内直连 OpenAI 兼容大模型（DeepSeek / 硅基流动 / 智谱 BigModel / 通义千问 / 火山方舟）与**零密钥确定性演练引擎**双轨运行。
   - **Stage 3 · 矢量动效与台词节奏编译 Agent**：自动匹配 16 组原创文化/校园 SVG 构图意象、Ken Burns 运镜方式、中文语速时长与字幕节奏。

3. **交互式矢量动效放映厅 & 实时精修工作台**
   - 支持 **墨韵玄黑（深色）** 与 **宣纸雅白（浅色）** 双主题切换，支持 `16:9`（1920×1080 横屏）与 `9:16`（1080×1920 竖屏短视频）一键切换。
   - 支持逐幕实时编辑标题、章节、旁白台词、视觉意象、运镜轨迹、停留时长、篆印与东方色板，所见即所得，并自动累计**人工协同修订次数**写入合规档案。

4. **全链路 AI 内容合规标识闭环（《人工智能生成合成内容标识办法》）**
   - **显式标识**：实时预览舞台与导出 MP4 成片右上角全片持续嵌入 `内容由人工智能生成 · 智绘校园创作工坊`。
   - **隐式标识**：导出 MP4 文件容器自动写入合规声明元数据（`comment` / `artist` / `title` / `description`）。
   - **一键留痕档案**：自动生成脱敏版《AI 应用说明与创作过程留痕报告》（支持 Markdown 与打印级 HTML 排版下载）。

5. **工业化 1080p 真实成片交付流水线**
   - 基于 `resvg-py`（Rust 高精度 SVG 光栅化）+ `Pillow`（高清中文字幕/篆印/AI 水印合成）+ `Edge-TTS`（中文自然配音，离线自动降级为纯算法五声调东方和声配乐轨）+ `FFmpeg`（Ken Burns 运镜、H.264 `yuv420p` + AAC 48kHz 立体声封装），一站式打包输出 `.mp4`、`.srt`、`.md` 脚本、合规报告与 `.zip` 全套交付包。

---

## 二、系统架构

```mermaid
flowchart LR
    UI["React + TypeScript 创作工坊\n(宣纸雅白 / 墨韵玄黑 · 16:9 / 9:16)"]
    API["FastAPI 后端服务\n(单端口同时托管 UI 与 API)"]
    A1["Stage 1: 网信合规审核 Agent"]
    A2["Stage 2: 分镜与视觉导演 Agent\n(国内 OpenAI 兼容 LLM / 零密钥引擎)"]
    A3["Stage 3: 矢量动效与节奏编译 Agent"]
    SVG["纯代码 SVG 原创构图引擎\n(4 大风格 × 16 组文化意象)"]
    EXP["FFmpeg 1080p 渲染交付管线\n(resvg-py + Pillow HUD + Edge-TTS/五声调和声)"]
    OUT["交付产物包\nMP4 / SRT / 分镜脚本 / 合规留痕报告 / ZIP"]

    UI --> API
    API --> A1 --> A2 --> A3
    A3 --> SVG
    SVG --> UI
    SVG --> EXP --> OUT
```

---

## 三、界面与真实 1080p 成片预览

| 宣纸雅白主题 · 《礼乐新生》水墨长卷 | 真实渲染 1080p MP4 成片关键帧（含中文字幕与 AI 标识） |
| --- | --- |
| ![宣纸雅白主题](docs/screenshots/studio_light_qilu_ink.png) | ![1080p MP4 关键帧](docs/screenshots/rendered_mp4_1080p_keyframe.png) |

| 东方木刻版画 · 《九秩长征路》实时编辑 | 一键生成《AI 应用说明与创作过程留痕报告》 |
| --- | --- |
| ![木刻版画风格](docs/screenshots/studio_woodblock_long_march.png) | ![AI 合规留痕报告](docs/screenshots/studio_compliance_report.png) |

---

## 四、快速启动（Windows 一键运行）

### 方式一：一键启动脚本（推荐，评委开箱即用）

前置条件：已安装 Python 3.10+、Node.js 18+ 与 FFmpeg（加入 PATH）。在项目根目录运行：

```powershell
.\start.ps1
```

脚本将自动创建 `.venv`、安装后端依赖、构建 `frontend/dist` 并在单端口启动服务：  
打开浏览器访问 **http://127.0.0.1:8000** 即可直接体验全部功能与 1080p MP4 导出。

> 如需在代码修改后强制重新编译前端，运行 `.\start.ps1 -Rebuild`。

### 方式二：前后端分离开发模式

```powershell
# 1. 启动后端（端口 8000）
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --port 8000

# 2. 另开终端启动前端（端口 5173，自动代理 /api 到 8000）
cd frontend
npm install
npm run dev
```

---

## 五、大模型与密钥安全配置（双轨模式）

1. **零密钥极速演练模式（默认）**：无需配置任何 API Key，启动即可完整运行三阶段多智能体管线、编辑分镜、生成合规报告并渲染导出真实 1080p MP4。
2. **接入国内直连 OpenAI 兼容大模型（可选）**：
   - 复制 `.env.example` 为 `.env.local` 并填入 `LLM_API_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL`（支持 DeepSeek、硅基流动、智谱 BigModel、通义千问、火山方舟等）。
   - 或在界面右上角点击 **「模型配置」** 输入临时会话密钥（仅存于浏览器 `sessionStorage`，关闭页面即清除，绝不写入磁盘）。
   - `.env.local` 已被 `.gitignore` 严格忽略，绝不会提交至代码仓库或泄露于接口日志与合规报告中。

---

## 六、自动化测试与构建验证

```powershell
# 后端 API、三阶段管线与真实 1080p MP4 + ffprobe 自动化测试
.\.venv\Scripts\python.exe -m pytest -v backend/tests

# 前端 TypeScript 类型检查与生产构建
cd frontend
npm run build
```

---

## 七、原创与合规声明

- 本工具及内置专题预设均为 **100% 原创程序化代码与正能量高校思政科普文案**，不含任何商业广告、付费代写引导或第三方版权动漫/游戏/影视 IP 素材。
- 严格落实《人工智能生成合成内容标识办法》，默认开启画面显式标识、MP4 文件隐式元数据声明与全过程留痕档案导出。
