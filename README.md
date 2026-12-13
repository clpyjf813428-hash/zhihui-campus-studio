# 智绘校园（ZhiHui Campus Studio）

> 面向高校网络文化与思政科普的 **AI 漫剧与微视频自动化创作工坊**  
> 曲阜师范大学校赛 & 第九届全国大学生网络文化节 · **数智新技艺（AI创作工具应用）** 原创作品

![智绘校园主工作台（墨韵玄黑主题 · 《声纹迷局》）](docs/screenshots/studio_dark_anti_fraud.png)

## 一、项目定位与核心特性

**智绘校园（ZhiHui Campus Studio）** 是一款 100% 原创、零第三方商业 IP、开箱即用的高校全栈 AI 漫剧创作工坊，帮助高校师生与校园融媒体团队将正能量校园选题（反诈防骗、曲园校史强国印记、齐鲁优秀传统文化、纪念红军长征胜利 90 周年等）转化为具备东方美学质感的 **纯代码多层次 SVG 矢量动效漫剧**，并同步导出真实可用的 **1080p MP4 成片、SRT 字幕、分镜台本与脱敏版 AI 合规留痕档案**。

### 核心亮点

1. **四大高校网络育人精品专题片库（开箱即用）**
   | 专题编号 | 作品名称 | 对应高校网络育人主题 | 默认视觉美学 | 分镜幕数 |
   | --- | --- | --- | --- | --- |
   | `anti-fraud` | 《声纹迷局》 | 校园 AI 换脸 / 拟声防诈骗科普（网络安全宣传） | 赛博反诈警示 | 7 幕 |
   | `quyuan-history` | 《杏坛星火》 | 曲园校史里的强国印记（校史里的强国印记） | 新国潮漫剧 | 7 幕 |
   | `qilu-culture` | 《礼乐新生》 | 齐鲁儒韵与中华优秀传统文化（讲好中国故事） | 水墨长卷 | 7 幕 |
   | `long-march-90` | 《九秩长征路》 | 纪念红军长征胜利 90 周年（长征胜利 90 周年） | 东方木刻版画 | 7 幕 |

2. **透明可审计的三阶段多智能体创作管线**
   - **Stage 1 · 网信合规与主题导向审核 Agent**：正向导向核验、自动拦截净化商业广告/付费代写与第三方商业 IP，强制启用 AI 显隐双标识。
   - **Stage 2 · 分镜与视觉导演 Agent**：支持国内直连 OpenAI 兼容大模型（DeepSeek / 硅基流动 / 智谱 BigModel / 通义千问 / 火山方舟）与**零密钥确定性分镜引擎**双轨运行。
   - **Stage 3 · 矢量动效与台词节奏编译 Agent**：自动匹配 16 组多层次原创东方文化/校园 SVG 构图、6 种 Ken Burns 运镜轨迹与中文自然语速停留时长。

3. **现代东方编辑部界面（[`DESIGN.md`](DESIGN.md)）与 35mm 胶片审片台**
   - 确立统一视觉记忆点 **朱砂方印 + 胶片时间轴画框**，支持 **墨韵玄黑（深色）** 与 **宣纸雅白（浅色）** 双主题切换，支持 `16:9`（1920×1080）与 `9:16`（1080×1920）双端无损自适应。
   - 逐幕实时编辑章节、标题、旁白台词、视觉意象、运镜轨迹、停留时长、朱砂篆印与东方色板，自动累计**人工协同修订次数**写入合规档案。

4. **全链路落实《人工智能生成合成内容标识办法》（2025）**
   - **显式标识**：预览舞台与导出 MP4 成片右上角持续展示 `内容由人工智能生成 · 智绘校园创作工坊`。
   - **隐式标识**：导出 MP4 文件容器自动写入合规声明元数据（`comment` / `artist` / `title` / `description`），支持 `ffprobe` 机器校验。
   - **脱敏留痕档案**：自动生成《AI 应用说明与创作过程留痕报告》（支持 Markdown 与打印级 HTML 下载，绝不含 API 密钥）。

5. **工业级 1080p 成片渲染交付流水线**
   - 基于 `resvg-py`（Rust 高精度 SVG 光栅化）+ `Pillow`（`Noto Serif SC` 粗体标题、避头尾中文字幕、精确 `01 / 07` 幕次刻度、朱砂方印与显式水印）+ `Edge-TTS`（中文自然配音，离线自动降级为纯算法中国五声调东方和声配乐轨）+ `FFmpeg`（Ken Burns 运镜、H.264 `yuv420p` + AAC 48kHz 立体声），单次导出打包输出 `.mp4`、`.srt`、`.md` 台本、合规报告与 `.zip` 交付包。

---

## 二、系统架构

```mermaid
flowchart LR
    UI["React + TypeScript 创作工坊\n(宣纸雅白 / 墨韵玄黑 · 16:9 / 9:16)"]
    API["FastAPI 后端服务\n(单端口同时托管 UI 与 API)"]
    A1["Stage 1: 网信合规审核 Agent"]
    A2["Stage 2: 分镜与视觉导演 Agent\n(国内直连 LLM / 零密钥本地引擎)"]
    A3["Stage 3: 矢量动效与节奏编译 Agent"]
    SVG["纯代码多层次东方 SVG 引擎\n(4 大风格 × 16 组全幅文化意象)"]
    EXP["FFmpeg 1080p 渲染交付管线\n(resvg-py + Pillow HUD + Edge-TTS/五声调和声)"]
    OUT["6 件套竞赛交付包\nMP4 / SRT / 分镜脚本 / 合规留痕报告 / ZIP"]

    UI --> API
    API --> A1 --> A2 --> A3
    A3 --> SVG
    SVG --> UI
    SVG --> EXP --> OUT
```

---

## 三、界面与真实 1080p 成片实拍

| 宣纸雅白主题 · 《礼乐新生》全幅泰山云海 | 真实导出 1080p MP4 关键帧 · 《杏坛星火》（含 `01 / 07` 幕次与 AI 标识） |
| --- | --- |
| ![宣纸雅白主题](docs/screenshots/studio_light_qilu_ink.png) | ![杏坛星火 1080p 关键帧](docs/screenshots/mp4_keyframe_quyuan_history.png) |

| 真实导出 1080p MP4 关键帧 · 《声纹迷局》 | 真实导出 1080p MP4 关键帧 · 《礼乐新生》 |
| --- | --- |
| ![声纹迷局 1080p 关键帧](docs/screenshots/mp4_keyframe_anti_fraud.png) | ![礼乐新生 1080p 关键帧](docs/screenshots/mp4_keyframe_qilu_culture.png) |

| 东方木刻版画 · 《九秩长征路》分镜精修台 | 脱敏版《AI 应用说明与创作过程留痕报告》 |
| --- | --- |
| ![木刻版画风格](docs/screenshots/studio_woodblock_long_march.png) | ![AI 合规留痕报告](docs/screenshots/studio_compliance_report.png) |

---

## 四、竞赛申报交付物索引

| 交付类别 | 路径 | 说明 |
| --- | --- | --- |
| 统一视觉设计规范 | [`DESIGN.md`](DESIGN.md) | 墨韵玄黑 / 宣纸雅白 Tokens、字体层级与「朱砂方印 + 胶片画框」规范 |
| 16 页竞赛答辩 PPT | [`deliverables/deck/智绘校园_第九届网络文化节数智新技艺申报PPT.pptx`](deliverables/deck/智绘校园_第九届网络文化节数智新技艺申报PPT.pptx) | 原生可编辑 `.pptx`（含 16 页中文答辩演讲备注）+ [`presentation.html`](deliverables/deck/presentation.html) + [`DECK.md`](deliverables/deck/DECK.md) |
| 申报说明与合规白皮书 | [`deliverables/docs/智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx`](deliverables/docs/智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx) | 原生 `.docx` + [`whitepaper.html`](deliverables/docs/whitepaper.html) + Markdown 源码 + [`DOC.md`](deliverables/docs/DOC.md) |
| 1080p 样片批量导出脚本 | [`scripts/export_competition_samples.py`](scripts/export_competition_samples.py) | 一键渲染 3 部完整 7 幕 1080p 样片（`ffprobe` 校验 + 关键帧提取） |

---

## 五、快速启动（Windows 一键运行）

### 方式一：一键启动脚本（推荐，评委开箱即用）

前置条件：已安装 Python 3.10+、Node.js 18+ 与 FFmpeg（加入 PATH）。在项目根目录运行：

```powershell
.\start.ps1
```

脚本将自动创建 `.venv`、安装后端依赖、构建 `frontend/dist` 并在单端口启动服务：  
打开浏览器访问 **http://127.0.0.1:8000** 即可直接体验全部功能与 1080p MP4 导出。

> 如需在代码修改后强制重新编译前端，运行 `.\start.ps1 -Rebuild`。

### 方式二：批量生成三部 1080p 竞赛样片与申报材料

```powershell
# 1. 渲染 3 部 7 幕 1080p MP4 样片 + ffprobe 校验 + 关键帧提取
.\.venv\Scripts\python.exe scripts\export_competition_samples.py

# 2. 重新生成 16 页原生 PPTX + HTML 演示文稿
.\.venv\Scripts\python.exe scripts\build_competition_deck.py

# 3. 重新生成打印级白皮书 HTML + 原生 DOCX
.\.venv\Scripts\python.exe scripts\build_competition_whitepaper.py
```

---

## 六、大模型与密钥安全配置（双轨模式）

1. **零密钥本地演练模式（默认）**：无需配置任何 API Key，启动即可完整运行三阶段多智能体管线、精修分镜、导出合规留痕报告并渲染 1080p MP4。
2. **接入国内直连 OpenAI 兼容大模型（可选）**：
   - 复制 `.env.example` 为 `.env.local` 并填入 `LLM_API_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL`（支持 DeepSeek、硅基流动、智谱 BigModel、通义千问、火山方舟等）。
   - 或在界面右上角点击 **「模型配置」** 填写临时会话密钥（仅存于浏览器 `sessionStorage`，关闭页面即清除，绝不写入磁盘）。
   - `.env.local` 已被 `.gitignore` 严格忽略，绝不会提交至代码仓库或泄露于接口日志与合规报告中。

---

## 七、自动化测试与构建验证

```powershell
# 后端 API、三阶段管线、01/07 幕次、SVG 栅格化与真实 1080p MP4 + ffprobe 回归测试
.\.venv\Scripts\python.exe -m pytest -v backend/tests

# 前端 TypeScript 类型检查与生产构建
cd frontend
npm run build

# 无头 Microsoft Edge CDP 端到端与移动端零溢出检查
.\.venv\Scripts\python.exe scripts\capture_e2e_screenshots.py --studio
```

---

## 八、原创与合规声明

- 本工具、内置专题预设与所有申报材料均为 **100% 原创程序化代码与正能量高校思政科普文案**，不含任何商业广告、付费代写引导或第三方版权动漫/游戏/影视 IP 素材。
- 严格落实《人工智能生成合成内容标识办法》（2025），默认开启画面显式标识、MP4 文件隐式元数据声明与全过程脱敏留痕档案导出。
