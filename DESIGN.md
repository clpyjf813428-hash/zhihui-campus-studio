# Design System: 智绘校园（ZhiHui Campus Studio）

> 适用项目：曲阜师范大学校赛 & 第九届全国大学生网络文化节「数智新技艺（AI创作工具应用）」  
> 本文件为 Web 创作工坊、1080p MP4 导出画面、竞赛答辩 PPT（`deliverables/deck/DECK.md`）与申报白皮书（`deliverables/docs/DOC.md`）的统一视觉真理源。

---

## 0. Dials（设计标尺）

`VARIANCE: 7 | MOTION: 5 | DENSITY: 5`

- **VARIANCE = 7（非对称编辑部格局）**：禁止居中堆砌式 SaaS 模板。采用「左 390px 创作指令与多智能体审核纵栏 + 右自适应主放映画框与时间轴精修区」非对称双栏结构；顶部专题展架采用带胶片序号与当前聚焦高亮的片库条，而非同质三卡片。
- **MOTION = 5（克制片场动效）**：所有动效严格服务于放映运镜（Ken Burns `zoom/pan/crane`）与按钮触感反馈，严禁炫技粒子与霓虹呼吸灯；全部动效封装在 `@media (prefers-reduced-motion: no-preference)` 下，默认内容立即可见。
- **DENSITY = 5（编辑部工具平衡态）**：既保证多幕脚本、意象、运镜与色板一屏可控，又为放映舞台与阅读留白留出呼吸空间；数字、时间码与幕次编号全部使用等宽 `tabular-nums`。

---

## 1. Atmosphere（视觉气质）

**现代东方编辑部 × 胶片放映台（Modern Oriental Editorial Studio）**。  
系统提供两套一以贯之的材质语境，拒绝通用深蓝科技模板与 AI 蓝紫渐变：

1. **墨韵玄黑（Lacquer Obsidian Dark · 默认）**：模拟暗房审片台与徽墨漆面，衬托高对比度矢量画面与暖金线描，长时间审片不刺眼。
2. **宣纸雅白（Xuan Paper Editorial Light）**：模拟古籍书院笺纸与画册展陈，温润米白底色搭配朱砂印色与淡墨文字，适合课堂大屏投影与评审现场演示。

---

## 1b. Signature Element（唯一核心记忆点 · Mandatory）

**朱砂方印 + 胶片时间轴画框（Cinnabar Square Seal + Filmstrip Timeline Frame）**

- **所处层级**：材质与结构画框层（Materiality & Structural Framing）。
- **品牌归属**：将曲阜齐鲁金石篆刻（双字朱砂方印、内嵌细线边框）与电影分镜胶片齿孔/等宽幕次计步器（`01 / 07`）融为一体。这是“齐鲁人文底蕴 + 高校 AI 漫剧工业管线”的专属视觉转译，而非组件库通用特效。
- **全媒介持续贯彻**：
  - Web 顶栏品牌印章（`智绘`）、放映舞台左上角逐幕篆印（`警觉`/`启航`/`岱宗`/`启程`）、舞台底部胶片齿孔时间轴与幕次计步器；
  - 分镜缩略片条的胶片帧号边框；
  - 导出 1080p MP4 成片的左上角高清朱砂印章 + 右下角准确幕次进度（`01 / 07` .. `07 / 07`）；
  - 竞赛答辩 PPT 每一页的章节朱砂印与底栏片号刻度；
  - 申报白皮书的封面印记与节首索引标尺。

---

## 2. Palette and Roles（色板与色彩禁令）

原则：**单一主强调色（朱砂印红，饱和度 < 70%）+ 绝对克制的中性墨纸基底**；严禁纯黑 `#000000`、严禁 AI 紫/蓝霓虹发光、严禁浏览器默认亮蓝控件。

### 2.1 墨韵玄黑（Dark Studio Tokens）

| 色彩名称 | Hex / Token | 功能角色 |
| --- | --- | --- |
| 漆墨玄底 | `#0D1117` (`--bg-page`) | 页面主底色（深漆墨，绝不用 `#000000`） |
| 松烟石面 | `#141A23` (`--bg-surface`) | 主功能面板底面 |
| 端砚浮层 | `#1B2330` (`--bg-elevated`) | 按钮、片库卡、审核阶段卡片 |
| 砚池深槽 | `#0F151E` (`--bg-input`) | 输入框、代码/留痕预览槽 |
| 宣白主文 | `#F4EFE6` (`--text-primary`) | 一级标题与核心正文（WCAG AAA） |
| 素麻次文 | `#B7B1A4` (`--text-secondary`) | 二级说明与旁白摘要（WCAG AA+） |
| 淡灰注脚 | `#8B929E` (`--text-muted`) | 辅助标签与元数据（WCAG AA） |
| **朱砂印红（唯一主强调色）** | `#C84231` (`--accent-crimson`) | 主操作 CTA、当前选中画框、表单焦点环、滑块轨道、朱砂方印 |
| 泥金线描（辅助金属中性色） | `#D4AD63` (`--accent-gold`) | 细线框饰、幕次角标与次级描边，绝不作为大面积霓虹底色 |
| 石青合规（语义状态色） | `#2B9E89` (`--accent-jade`) | 仅用于“合规校验通过 / 导出就绪”语义状态 |
| 绛红告警（语义错误色） | `#E05A4F` (`--accent-danger`) | 仅用于内联错误提示框与校验警告 |

### 2.2 宣纸雅白（Light Editorial Tokens）

| 色彩名称 | Hex / Token | 功能角色 |
| --- | --- | --- |
| 古宣纸底 | `#F5EFE3` (`--bg-page`) | 宣纸温润画布底色 |
| 素笺面板 | `#FFFDF8` (`--bg-surface`) | 干净纸面容器 |
| 册页衬底 | `#EFE7D7` (`--bg-elevated`) | 交互片库卡、阶段卡片与时间轴槽 |
| 抄笺入框 | `#FAF6EE` (`--bg-input`) | 表单输入区 |
| 墨砚主文 | `#1C211E` (`--text-primary`) | 浓墨主标题与正文 |
| 淡墨次文 | `#4A514C` (`--text-secondary`) | 次级说明文字 |
| 灰石注脚 | `#696E66` (`--text-muted`) | 辅助提示与时间码 |
| **朱砂印红（唯一主强调色）** | `#A63429` (`--accent-crimson`) | 印泥主色、主 CTA、激活态边框、滑块与焦点环 |
| 赭金线描 | `#9A702A` (`--accent-gold`) | 细线边框与章节眉题 |
| 石青合规 | `#1E6F60` (`--accent-jade`) | 合规核验通过状态 |
| 告警朱赤 | `#B83227` (`--accent-danger`) | 内联错误提示 |

---

## 3. Typography（中文字体体系 · 国内完全离线可用）

全部使用本机与中文系统稳定可用的字体栈，**零外部海外 CDN 依赖**，彻底杜绝回退至粗糙宋体或默认西文 `Inter`。

- **Display / 标题衬线（东方刊物感）**：`"Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", Georgia, serif`
  - 依靠字重（700）与墨色对比建立层级，字号使用 `clamp()` 流体缩放，拒绝夸张大字号。
  - 在 Pillow 导出 1080p MP4 时，对 `NotoSerifSC-VF.ttf` 显式设置可变字重轴 `wght=700`，确保成片标题挺拔清晰。
- **Body / 界面无衬线**：`"Noto Sans SC", "Microsoft YaHei UI", "PingFang SC", system-ui, sans-serif`
  - 正文阅读宽度上限 `65ch`，行高 `1.55–1.65`，移动端正文不低于 `1rem`。
- **Mono / 时间码与数据指标**：`"Cascadia Mono", "Consolas", "JetBrains Mono", monospace`
  - 开启 `font-variant-numeric: tabular-nums`，用于 `01 / 07` 幕次、时长 `00:12.4 / 00:38.0`、毫秒耗时与分辨率参数。
- **明确禁用**：`Inter`、`Arial`、`Calibri`、无字重控制的原始 `SimSun`、渐变填充大标题。

---

## 4. Components（组件材质与必备状态）

- **按钮（`.btn`）**：圆角 `8px`，按下具触感反馈（`:active { transform: translateY(1px) scale(0.985); }`），无外发光；键盘聚焦显示 `2px solid var(--accent-crimson)` 清晰焦点环；触控目标移动端不低于 `44px`。
- **表单与滑块**：标签始终位于输入框上方（Label Above），辅助字数在右侧对齐，内联报错紧贴下方（Error Below），严禁浮动标签；滑块强制 `accent-color: var(--accent-crimson)` 并自定义朱砂拇指与轨道，杜绝系统默认蓝条。
- **面板与卡片**：主容器采用 `1px` 细边 + 同色系低饱和柔和阴影；高频编辑区使用网格间距与水平分割线替代套娃盒子。
- **加载态（Loading）**：生成分镜与渲染 MP4 时，展示与真实 16:9 / 9:16 放映框和交付产物条结构一致的**骨架屏（Skeleton）**与阶段进度条，不以单一转圈图标敷衍。
- **空态（Empty）**：分镜为空或尚未产出交付包时，给出可点击的引导动作（“一键载入四大专题”或“新增首幕分镜”），杜绝空白或“暂无数据”。
- **错态（Error）**：网络/生成/渲染/朗读异常均以清晰内联提示条（左朱红竖线 + 可操作恢复按钮）呈现，绝不静默吞错。
- **通知吐司（Toast）**：固定于**右上角安全区**（`top: 82px; right: 22px`），绝不遮挡顶栏按钮、舞台画面或底栏时间码与运镜信息。

---

## 5. Layout & Responsive（网格布局与响应式底线）

- 主容器：`max-width: 1560px; margin: 0 auto;`，外壳高度使用 `min-height: 100dvh`（严禁 `100vh` / `h-screen`）。
- 桌面双栏：`.workbench-grid { display: grid; grid-template-columns: 390px minmax(0, 1fr); gap: 18px; }`。
- 断点折叠：`<= 1180px` 折叠为单栏；`<= 768px` 所有多列表单、专题片库与顶栏按钮自然折行并单列排布；`320px` 窄屏保证 **零横向滚动条（Zero Horizontal Overflow）**。
- 安全层叠：仅在系统级容器（顶栏 `z-index: 40`、弹窗 `z-index: 60`、安全区提示 `z-index: 50`）使用克制层级，杜绝元素互相覆盖。

---

## 6. Motion（轻量化动效规范）

- **最轻层级**：优先纯 CSS 动画（Ken Burns 缩放/平移、细微浮光），仅动画化 `transform` 与 `opacity`，绝不触碰 `width/height/top/left`。
- **无障碍兜底**：所有 `@keyframes` 与平滑过渡包裹在 `@media (prefers-reduced-motion: no-preference)` 内；减少动态效果偏好下画面保持清晰静态构图。
- **生命周期清理**：`CinemaStage` 的 `requestAnimationFrame` 与 `speechSynthesis`、`App` 的定时器均在 `useEffect` 清理函数中严格销毁。

---

## 7. Anti-Patterns（严格禁止清单）

1. **禁止视觉 AI 味**：不用 `Inter`、不用 `#000000`、不用蓝紫霓虹渐变/发光圆点、不用浏览器默认蓝滑块、不用 Emoji 充当界面图标、不用三张完全相同的营销卡片。
2. **禁止视觉遮挡**：Toast 不得压住时间码/播放栏；AI 合规标识始终位于画框右上安全区，与左上朱砂篆印标题零碰撞。
3. **禁止中文 AI 套话**：严禁出现“赋能千行百业”“开启智能新时代”“一站式全链路智慧生态”“打造极致体验”“随着数字化浪潮席卷而来”等空泛套话，一律用具体校园场景、实测参数与清晰动词表达。
4. **禁止越线合规项**：零商业广告、零付费代写引导、零第三方商业动漫/游戏/影视版权 IP、零密钥落盘或泄露。
