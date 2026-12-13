import type {
  CameraMotion,
  SceneMotif,
  ScenePalette,
  StoryboardProject,
  VisualStyle,
} from "../types/studio";

export const STYLE_OPTIONS: Array<{
  id: VisualStyle;
  label: string;
  en: string;
  desc: string;
  swatches: [string, string, string];
}> = [
  {
    id: "woodblock",
    label: "东方木刻版画",
    en: "WOODBLOCK",
    desc: "刀锋刻痕 · 朱红炭墨",
    swatches: ["#1E1815", "#C83E2B", "#E8C27A"],
  },
  {
    id: "guochao",
    label: "新国潮漫剧",
    en: "GUOCHAO",
    desc: "黛青鎏金 · 东方书院",
    swatches: ["#12232E", "#D9533B", "#F2C572"],
  },
  {
    id: "cyber-guard",
    label: "赛博反诈警示",
    en: "CYBER GUARD",
    desc: "深蓝雷达 · 声纹护盾",
    swatches: ["#0A1322", "#00D1B2", "#FF5E5B"],
  },
  {
    id: "ink-scroll",
    label: "水墨长卷",
    en: "INK SCROLL",
    desc: "宣纸留白 · 远山淡墨",
    swatches: ["#EFE7D6", "#9E3328", "#1F2421"],
  },
];

export const MOTION_OPTIONS: Array<{ id: CameraMotion; label: string }> = [
  { id: "zoom-in", label: "缓推镜头（Zoom In）" },
  { id: "zoom-out", label: "拉远全景（Zoom Out）" },
  { id: "pan-right", label: "长卷右移（Pan Right）" },
  { id: "pan-left", label: "长卷左移（Pan Left）" },
  { id: "crane-up", label: "仰升镜头（Crane Up）" },
  { id: "dramatic-push", label: "戏剧急推（Dramatic Push）" },
];

export const MOTIF_OPTIONS: Array<{ id: SceneMotif; label: string; group: string }> = [
  { id: "voiceprint-wave", label: "声纹波谱", group: "反诈安全" },
  { id: "deepfake-split", label: "算法画皮裂变", group: "反诈安全" },
  { id: "campus-shield", label: "校园数字护盾", group: "反诈安全" },
  { id: "cyber-alert", label: "雷达破绽预警", group: "反诈安全" },
  { id: "apricot-altar", label: "杏坛飞檐古亭", group: "校史人文" },
  { id: "campus-gate", label: "学府巍峨校门", group: "校史人文" },
  { id: "torch-beacon", label: "青春星火火炬", group: "校史人文" },
  { id: "scroll-archive", label: "古卷青灯典籍", group: "校史人文" },
  { id: "taishan-sunrise", label: "岱宗云海日出", group: "齐鲁传统" },
  { id: "bamboo-slips", label: "仁和简牍竹简", group: "齐鲁传统" },
  { id: "bronze-chimes", label: "礼乐青铜编钟", group: "齐鲁传统" },
  { id: "guochao-pavilion", label: "数智国潮阁楼", group: "齐鲁传统" },
  { id: "luding-bridge", label: "铁索飞渡绝壁", group: "红色长征" },
  { id: "snowy-ridge", label: "雪山铸魂险峰", group: "红色长征" },
  { id: "red-banner", label: "漫卷红旗曙光", group: "红色长征" },
  { id: "starry-lantern", label: "星河校园花灯", group: "青春接力" },
];

export const CURATED_PALETTES: Array<{ name: string; palette: ScenePalette }> = [
  {
    name: "朱砂炭墨（版画）",
    palette: {
      bg_primary: "#1E1815",
      bg_secondary: "#3A1D19",
      accent: "#C83E2B",
      highlight: "#E8C27A",
      ink: "#F4EBDC",
    },
  },
  {
    name: "黛青鎏金（国潮）",
    palette: {
      bg_primary: "#12232E",
      bg_secondary: "#214252",
      accent: "#D9533B",
      highlight: "#F2C572",
      ink: "#FAF3E3",
    },
  },
  {
    name: "玄蓝警报（反诈）",
    palette: {
      bg_primary: "#08111F",
      bg_secondary: "#13294B",
      accent: "#00D1B2",
      highlight: "#FF5E5B",
      ink: "#E6F4FF",
    },
  },
  {
    name: "宣纸淡墨（水墨）",
    palette: {
      bg_primary: "#F2EBDC",
      bg_secondary: "#D8CCB4",
      accent: "#9E3328",
      highlight: "#B88A44",
      ink: "#1F2421",
    },
  },
  {
    name: "翡翠石青（新生）",
    palette: {
      bg_primary: "#0E2228",
      bg_secondary: "#1D4649",
      accent: "#2FB39B",
      highlight: "#F4C968",
      ink: "#F5F2E8",
    },
  },
];

export const TOPIC_SUGGESTIONS: Array<{ label: string; prompt: string }> = [
  {
    label: "AI拟声反诈",
    prompt: "大学生识破奖助学金补录与实验室采购垫付类 AI 实时换脸拟声诈骗，牢记 96110 与校保卫处双重核验",
  },
  {
    label: "曲园西联星火",
    prompt: "从 1955 年济南初创到 1956 年迁址曲阜，讲述西联教室灯火、犁牛之子品格、中国教师博物馆与乡村支教微课接力",
  },
  {
    label: "泰山礼乐新译",
    prompt: "以水墨长卷串联泰山日出、鲁壁藏书、《论语》竹简、汉魏碑刻传拓与曲阜楷木雕刻，用代码讲好齐鲁非遗故事",
  },
  {
    label: "长征胜利90载",
    prompt: "纪念红军长征胜利 90 周年（1934 秋出征至 1936 年 10 月三军会师）：以木刻版画致敬不朽长征精神与青年新征程",
  },
];

// Minimal built-in fallback preset when running pure static frontend without FastAPI backend
export const STATIC_FALLBACK_PRESETS: StoryboardProject[] = [
  {
    project_id: "preset-anti-fraud",
    preset_id: "anti-fraud",
    title: "《声纹迷局》",
    subtitle: "校园 AI 换脸与拟声反诈科普漫剧",
    theme_category: "网络安全宣传",
    topic_prompt: "聚焦大学生群体高发的 AI 拟声与实时换脸诈骗，普及校园反诈铁律。",
    style: "cyber-guard",
    aspect_ratio: "16:9",
    author_unit: "高校网络文明与安全素养创作团队",
    generation_mode: "preset",
    model_display: "智绘校园静态离线演练引擎 v1.0",
    created_at: new Date().toISOString(),
    compliance: {
      standard: "《人工智能生成合成内容标识办法》（2025）",
      visible_label: "内容由人工智能生成 · 智绘校园创作工坊",
      implicit_metadata_embedded: true,
      originality_statement: "原创校园网络安全科普脚本与纯代码矢量画面，零第三方版权素材。",
      human_edit_count: 0,
      reviewed_at: new Date().toISOString(),
    },
    pipeline_logs: [
      {
        stage_id: "compliance_guard",
        agent_name: "网信合规与主题导向审核 Agent",
        status: "passed",
        summary: "主题契合高校网络安全宣传导向，内容正向且具备实操反诈价值。",
        details: ["零商业导流、零第三方 IP 侵权元素。", "已开启显式 AI 生成标识。"],
        duration_ms: 380,
      },
      {
        stage_id: "storyboard_director",
        agent_name: "电影级分镜与视觉导演 Agent",
        status: "completed",
        summary: "构建 6 幕悬念引入—破绽识破—口诀固化三段式赛博警示分镜。",
        details: ["采用玄蓝警报基调配青绿护盾与朱红预警信号。"],
        duration_ms: 610,
      },
      {
        stage_id: "svg_motion_compiler",
        agent_name: "矢量动效与台词节奏编译 Agent",
        status: "completed",
        summary: "编译 6 组纯代码矢量构图与同步中文字幕时间轴。",
        details: ["支持 16:9 与 9:16 双端无损自适应。"],
        duration_ms: 290,
      },
    ],
    scenes: [
      {
        id: "af-1",
        index: 1,
        chapter: "第一幕 · 深夜来电",
        title: "熟悉的声音，陌生的危机",
        narration: "深夜十一点，手机弹出“教务老师”视频来电，熟悉的声音急称奖助学金补录或实验室采购需立刻垫付周转。",
        visual_cue: "深蓝夜色中的声纹波谱剧烈跳动，高频红线暗藏失真噪点。",
        motif: "voiceprint-wave",
        camera_motion: "zoom-in",
        duration_sec: 5.5,
        mood: "悬疑紧张",
        seal_text: "警觉",
        palette: {
          bg_primary: "#08111F",
          bg_secondary: "#112642",
          accent: "#00D1B2",
          highlight: "#FF5E5B",
          ink: "#E8F3FF",
        },
      },
      {
        id: "af-2",
        index: 2,
        chapter: "第二幕 · 算法画皮",
        title: "三秒音频，如何拼出伪装面孔",
        narration: "不法分子截取你在社交平台公开的几秒语音与正脸照片，利用深度合成模型实时驱动拟声换脸。",
        visual_cue: "画面左右裂变为真实像素与算法网格，几何面具折射出异常边缘光晕。",
        motif: "deepfake-split",
        camera_motion: "dramatic-push",
        duration_sec: 5.5,
        mood: "冷静剖析",
        seal_text: "识伪",
        palette: {
          bg_primary: "#0B1426",
          bg_secondary: "#1D2246",
          accent: "#38BDF8",
          highlight: "#F43F5E",
          ink: "#EEF6FF",
        },
      },
      {
        id: "af-3",
        index: 3,
        chapter: "第三幕 · 毫秒破绽",
        title: "细看下颌伪影与唇音延迟裂痕",
        narration: "细看破绽：对方转头挥手时下颌边缘出现像素伪影，唇音存在细微延迟，眼神光与宿舍光源并不一致。",
        visual_cue: "警示扫描雷达锁定人脸轮廓与波形失真区间。",
        motif: "cyber-alert",
        camera_motion: "pan-right",
        duration_sec: 5.5,
        mood: "锐利侦察",
        seal_text: "辨真",
        palette: {
          bg_primary: "#111827",
          bg_secondary: "#2B1628",
          accent: "#F59E0B",
          highlight: "#EF4444",
          ink: "#F9FAFB",
        },
      },
      {
        id: "af-4",
        index: 4,
        chapter: "第四幕 · 暗号核验",
        title: "一句私密暗号，击穿虚假滤镜",
        narration: "冷静挂断视频，改用原存号码回拨或追问彼此约定的校园暗号，骗局瞬间现出原形。",
        visual_cue: "金色验证波纹击碎红色干扰线，点亮青绿安全光。",
        motif: "voiceprint-wave",
        camera_motion: "zoom-out",
        duration_sec: 5.5,
        mood: "机智破局",
        seal_text: "核验",
        palette: {
          bg_primary: "#091926",
          bg_secondary: "#0E3443",
          accent: "#10B981",
          highlight: "#FBBF24",
          ink: "#ECFDF5",
        },
      },
      {
        id: "af-5",
        index: 5,
        chapter: "第五幕 · 隐私护城",
        title: "守好声纹与肖像的日常边界",
        narration: "不随意向陌生链接授权人脸与麦克风，减少清晰证件照与长段原声暴露，从源头切断素材窃取。",
        visual_cue: "数字化校园穹顶升起青金防线，盾牌格栅隔绝异常信号。",
        motif: "campus-shield",
        camera_motion: "crane-up",
        duration_sec: 5.5,
        mood: "坚实守护",
        seal_text: "筑防",
        palette: {
          bg_primary: "#0A192F",
          bg_secondary: "#113654",
          accent: "#22D3EE",
          highlight: "#34D399",
          ink: "#F0FDFA",
        },
      },
      {
        id: "af-6",
        index: 6,
        chapter: "尾声 · 智护青春",
        title: "以数智之眼，守网络清风",
        narration: "算法可以模拟容颜，却无法伪造彼此守望的理性与清醒。智绘校园，与你共筑清朗网络空间。",
        visual_cue: "全景校园护盾化作璀璨星河，落款朱印沉稳定格。",
        motif: "starry-lantern",
        camera_motion: "zoom-in",
        duration_sec: 5.0,
        mood: "光明坚定",
        seal_text: "无诈",
        palette: {
          bg_primary: "#071524",
          bg_secondary: "#143952",
          accent: "#00D1B2",
          highlight: "#F5C451",
          ink: "#FFFFFF",
        },
      },
    ],
  },
];
