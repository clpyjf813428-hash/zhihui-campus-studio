# 智绘校园（ZhiHui Campus Studio）

> 面向高校网络文化、师范生乡村支教微课与思政科普的 **AI 漫剧自动化创作工坊**  
> 曲阜师范大学（曲阜 · 日照双校区）校赛 & 第九届全国大学生网络文化节 · **数智新技艺（AI创作工具应用）** 原创作品

![智绘校园主工作台（墨韵玄黑主题 · 《声纹迷局》）](docs/screenshots/studio_dark_anti_fraud.png)

## 一、项目定位与核心特性

**智绘校园（ZhiHui Campus Studio）** 是一款 100% 原创、零第三方商业 IP、开箱即用的高校全栈 AI 漫剧创作工坊，针对曲阜师范大学师范生教育实习/乡村支教微课制作门槛高以及高校融媒体出片周期长的真实痛点，将校园正能量选题转化为前后端同源的 **纯代码四层东方 SVG 矢量动效漫剧**，同步导出真实可用的 **1080p MP4 成片、SRT 字幕、分镜台本与 GB 45438-2025 合规留痕档案**，并原生适配曲师大易班轻应用嵌入模式（`?embed=yiban`）。

### 核心亮点

1. **四大曲园与全国赛精品专题片库（考据史实 · 开箱即用）**
   | 专题编号 | 作品名称 | 对应高校网络育人主题 | 默认视觉美学 | 史实与校园文化亮点 |
   | --- | --- | --- | --- | --- |
   | `anti-fraud` | 《声纹迷局》 | 网络安全宣传（校园 AI 换脸/拟声反诈） | 赛博反诈警示 | 奖助学金补录、实验室采购垫付、下颌伪影与唇音延迟、96110 与保卫处双核验 |
   | `quyuan-history` | 《杏坛星火》 | 校史里的强国印记（曲园七秩弦歌） | 新国潮漫剧 | 1955 年济南初创山东师范专科学校、1956 年迁址曲阜；犁牛之子、西联教室、中国教师博物馆、山海双校区与支教微课 |
   | `qilu-culture` | 《礼乐新生》 | 讲好中国故事（孔子故里齐鲁非遗） | 水墨长卷 | 泰山破晓、鲁壁藏书、汉魏碑刻传拓、楷木雕刻、《论语》竹简与青铜编钟 |
   | `long-march-90` | 《九秩长征路》 | 纪念红军长征胜利 90 周年（1936–2026） | 东方木刻版画 | 精准锚定 1934 年秋赣南星夜出征至 1936 年十月三军会师胜利 |

2. **透明可审计的三阶段多智能体管线与 5 领域零套话内核**
   - **Stage 1 · 网信合规与主题导向审核 Agent**：正向导向核验、自动净化商业广告/付费代写/商业动漫游戏 IP；同一审计引擎贯穿大模型输出、`/api/compliance/report` 与 `/api/export/bundle`，手工注入违规词直返 **HTTP 422**。
   - **Stage 2 · 分镜与视觉导演 Agent**：支持国内直连 OpenAI 兼容大模型（DeepSeek / 硅基流动 / 智谱 BigModel / 通义千问 / 火山方舟）与 **零密钥五领域确定性分镜引擎**（反诈/红史/非遗/校史/支教科普，零 AI 空泛套话）双轨运行。
   - **Stage 3 · 矢量动效与台词节奏编译 Agent**：自动匹配 16 组多层次原创东方 SVG 意象、6 种 Ken Burns 运镜轨迹与中文自然语速时长；左侧支持展开 Stage 1–3 审计与 Prompt 摘要，分镜台支持 **「按语速智能校准时长」** 一键校时。

3. **前后端 100% WYSIWYG 现代东方编辑部与易班轻应用模式（`?embed=yiban`）**
   - 继承 [`DESIGN.md`](DESIGN.md) 唯一视觉记忆点 **朱砂方印 + 胶片时间轴画框**，支持 **墨韵玄黑** 与 **宣纸雅白** 双主题、`16:9` 与 `9:16` 竖屏防遮挡双画幅自适应、顶栏首屏 **「一键导出 1080p」** 与 `FFmpeg 1080p 就绪` 状态指示。
   - 访问 `http://127.0.0.1:8000/?embed=yiban` 自动启用曲师大易班轻应用精简嵌入界面，无缝对接易班优课微课发布与校融媒体三审三校流程。

4. **全链路落实 GB 45438-2025 与《人工智能生成合成内容标识办法》（2025）**
   - **显式标识**：16:9 `26px` / 9:16 `30px` 高对比右上角水印全程可见，外挂 SRT 尾段同步追加 AI 生成属性声明。
   - **隐式标识与文件指纹**：MP4 容器自动写入结构化 `AIGC` JSON（含 `Label="1"`、`ProduceID`），导出后自动写入最终 `video_sha256` 摘要，支持 `ffprobe` 机器验真。
   - **格式化东方宣纸 HTML 留痕档案**：合规弹窗默认直接渲染格式化宣纸刊物 HTML 预览（支持切换 Markdown 源码与打印 PDF），绝不含 API 密钥字段。

5. **工业级 1080p 渲染交付与 2.5 秒离线熔断引擎**
   - `resvg-py` 1.12× 超采样光栅化 + `Pillow`（锁定 `Noto Serif SC 700` 粗体并彻底移除 `simsun.ttc` 回退、右侧独立 196px `01 / 07` 安全区、避头尾 2 行限制）+ `Semaphore(4)` 并发 Edge-TTS 与 **2.5 秒单次探针离线熔断**（断网即时切入风格适配古琴/鼓点/雷达和声轨）+ `FFmpeg` H.264 `yuv420p` + AAC 48kHz 封装，一次输出 6 件套 ZIP。

---

## 二、系统架构

```mermaid
flowchart LR
    UI["React + TypeScript 创作工坊\n(宣纸/玄黑 · 16:9/9:16 · ?embed=yiban)"]
    API["FastAPI 单端口后端\n(全链路 HTTP 422 合规门禁)"]
    A1["Stage 1: 网信合规审核 Agent"]
    A2["Stage 2: 分镜导演 Agent\n(国内直连 LLM / 零密钥 5 领域引擎)"]
    A3["Stage 3: 矢量动效与语速编译 Agent"]
    SVG["前后端同源四层东方 SVG 引擎\n(x ∈ [-1180,1180] 通幅 × 16 组意象)"]
    EXP["FFmpeg 1080p 渲染管线\n(resvg-py + 2.5s 熔断并发音轨 + GB 45438)"]
    OUT["6 件套竞赛交付包\nMP4 / SRT / 脚本 / 东方 HTML 留痕 / SHA-256 / ZIP"]

    UI --> API
    API --> A1 --> A2 --> A3
    A3 --> SVG
    SVG --> UI
    SVG --> EXP --> OUT
```

---

## 三、界面与真实 1080p 成片实拍

| 9:16 竖屏零遮挡审片 · 《杏坛星火》 | 宣纸雅白主题 · 《礼乐新生》全幅泰山云海 |
| --- | --- |
| ![9:16 竖屏零遮挡](docs/screenshots/studio_vertical_9_16.png) | ![宣纸雅白主题](docs/screenshots/studio_light_qilu_ink.png) |

| 真实导出 1080p 关键帧 · 《杏坛星火》（1955→1956 校史 + `01/07`） | 真实导出 1080p 关键帧 · 《声纹迷局》 |
| --- | --- |
| ![杏坛星火 1080p 关键帧](docs/screenshots/mp4_keyframe_quyuan_history.png) | ![声纹迷局 1080p 关键帧](docs/screenshots/mp4_keyframe_anti_fraud.png) |

| 真实导出 1080p 关键帧 · 《礼乐新生》 | 东方木刻版画 · 《九秩长征路》（1934→1936 史实 + 智能校时） |
| --- | --- |
| ![礼乐新生 1080p 关键帧](docs/screenshots/mp4_keyframe_qilu_culture.png) | ![木刻版画风格](docs/screenshots/studio_woodblock_long_march.png) |

| 格式化东方宣纸 HTML 版《AI 应用说明与创作过程留痕报告》 |
| --- |
| ![AI 合规留痕报告](docs/screenshots/studio_compliance_report.png) |

---

## 四、竞赛申报交付物索引

| 交付类别 | 路径 | 说明 |
| --- | --- | --- |
| 统一视觉设计规范 | [`DESIGN.md`](DESIGN.md) | 墨韵玄黑 / 宣纸雅白 Tokens、字体层级与「朱砂方印 + 胶片画框」规范 |
| 16 页竞赛答辩 PPT | [`deliverables/deck/智绘校园_第九届网络文化节数智新技艺申报PPT.pptx`](deliverables/deck/智绘校园_第九届网络文化节数智新技艺申报PPT.pptx) | 原生可编辑 `.pptx`（含易班轻应用对接专页、16 页中文答辩备注）+ [`presentation.html`](deliverables/deck/presentation.html) + [`DECK.md`](deliverables/deck/DECK.md) |
| 申报说明与合规白皮书 | [`deliverables/docs/智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx`](deliverables/docs/智绘校园_数智新技艺申报说明与AI合规留痕白皮书.docx) | 原生 `.docx` + [`whitepaper.html`](deliverables/docs/whitepaper.html) + Markdown 源码 + [`DOC.md`](deliverables/docs/DOC.md) |
| 1080p 样片批量导出脚本 | [`scripts/export_competition_samples.py`](scripts/export_competition_samples.py) | 一键渲染 3 部完整 7 幕 1080p 样片（`ffprobe` + 耗时 + `SHA-256` 校验） |

---

## 五、快速启动（Windows 一键运行）

前置条件：已安装 Python 3.10+、Node.js 18+ 与 FFmpeg（加入 PATH）。在项目根目录运行：

```powershell
.\start.ps1
```

脚本将前置核验 `ffmpeg` 可用性、自动创建 `.venv`（内置清华 PyPI 镜像兜底）、构建 `frontend/dist` 并在单端口启动服务：

- **标准全功能工作台**：`http://127.0.0.1:8000`
- **曲师大易班轻应用嵌入模式**：`http://127.0.0.1:8000/?embed=yiban`

> 如需在代码修改后强制重新编译前端，运行 `.\start.ps1 -Rebuild`。

### 批量生成三部 1080p 竞赛样片与申报材料

```powershell
# 1. 渲染 3 部 7 幕 1080p MP4 样片 + ffprobe / SHA-256 校验 + 关键帧提取
.\.venv\Scripts\python.exe scripts\export_competition_samples.py

# 2. 重新生成 16 页原生 PPTX + HTML 演示文稿
.\.venv\Scripts\python.exe scripts\build_competition_deck.py

# 3. 重新生成打印级白皮书 HTML + 原生 DOCX
.\.venv\Scripts\python.exe scripts\build_competition_whitepaper.py
```

---

## 六、大模型与密钥安全配置（双轨模式）

1. **零密钥本地演练模式（默认）**：无需配置任何 API Key，启动即可完整运行三阶段多智能体 5 领域剧本管线、精修分镜、导出东方 HTML 合规档案并渲染 1080p MP4。
2. **接入国内直连 OpenAI 兼容大模型（可选）**：
   - 复制 `.env.example` 为 `.env.local` 并填入 `LLM_API_BASE_URL`、`LLM_API_KEY`、`LLM_MODEL`（支持 DeepSeek、硅基流动、智谱 BigModel、通义千问、火山方舟等）。
   - 或在界面右上角点击 **「模型配置」** 填写临时会话密钥（仅存于浏览器 `sessionStorage`，关闭页面即清除，绝不写入磁盘）。
   - `.env.local` 已被 `.gitignore` 严格忽略，绝不会提交至代码仓库或泄露于接口日志与合规报告中。

---

## 七、自动化测试与构建验证（11 / 11 通过）

```powershell
# 后端 11 项全量测试（1955 史实、零套话、全链路 422 拦截、2.5s 熔断、无宋体回退、01/07、GB 45438 & SHA-256）
.\.venv\Scripts\python.exe -m pytest -v backend/tests

# 前端 TypeScript 类型检查与生产构建
cd frontend
npm run build

# 无头 Microsoft Edge CDP 端到端检视（9:16 零重叠、HTML 合规弹窗、?embed=yiban、320px 零溢出）
.\.venv\Scripts\python.exe scripts\capture_e2e_screenshots.py --studio
```

---

## 八、原创与合规声明

- 本工具、内置专题预设与所有申报材料均为 **100% 原创程序化代码与考据准确的高校思政科普文案**，不含任何商业广告、付费代写引导、第三方版权动漫/游戏/影视 IP 素材或虚构推广统计数据。
- 全链路严格落实 GB 45438-2025 与《人工智能生成合成内容标识办法》（2025），默认启用显式水印、SRT 字幕声明、MP4 容器结构化 `AIGC` 元数据、`video_sha256` 摘要及全链路 HTTP 422 违规阻断。
