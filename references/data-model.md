# 数据模型与内容标准（data-model）

所有内容集中在数据对象里（`TRIP` / `DB` / `SKILLS` / `POSES` / `PHOTO` / `CHECK` / `ARTICLES` / `WX_PLACES` / `MAP_POINTS`），视图函数只读取不硬编码。文案用简体中文；数字、单位、日期全站统一。**字段名可微调，但字段承载的信息不能少**（对照 `feature-parity.md`）。

## 1. 顶层数据 `TRIP`

```js
const TRIP = {
  title: "滇南冬游 · 2027",
  sub: "云南 11 日 · 8 人 · 2 辆车",     // 非自驾改为 "云南 11 日 · 8 人 · 公共交通"
  dates: "2027-01-06 — 01-16",
  start: "2027-01-06", end: "2027-01-16",
  days: 11, nights: 10, people: 8, rooms: 4, cars: 2, drivers: 4,
  distanceKm: 2230,
  // 出行方式（核心，不再强制自驾）
  transport: {
    mode: "self_drive",            // "self_drive" | "public" | "mixed"
    label: "2 辆车",               // 顶部 chip："8人 · 2车" / "8人 · 公共交通"
    rental: 900,                   // 元/辆（已确认才写）
    flightPerPerson: 1000,         // 元/人（已确认才写）
    note: "11 天 SUV，以实际合同为准"
  },
  fixedCosts: [
    { k: "租车", v: "900 元/辆 × 2 辆", note: "11 天 SUV，以实际合同为准" },
    { k: "往返机票", v: "约 1000 元/人", note: "按出发地实际购票为准" }
  ],
  budget: { totalMin: 30800, totalMax: 41520, perMin: 3850, perMax: 5190 }
};
```

`DB` 组织建议：

```js
const DB = {
  days: [],      // 11 条
  spots: [],     // 34 条（每个都详细）
  areas: {},     // { kunming:{...}, ... }
  segs: [],      // 9 段主路 {a,b,km,time,fee,road,note}
  nav: [],       // 逐日交通/导航 {day, legs:[...]}
  rests: [],     // 逐日休息/补给 {day, items:[...]}
  stations: [],  // 自驾=加油点；公共交通=车站/集散点/换乘点
  stays: [],     // 住宿分段
  foods: [],     // 美食
  topics: [],    // 锦囊索引
};
const SKILLS = [];   // 摄影技巧主题
const POSES = [];    // 姿势分组
const POSE_CELLS = []; // 雪碧图格子映射
const POSE_TIPS = [];  // 多人/家长团合影口诀（8 条）
const PHOTO = [];    // 出片时间表按天
const CHECK = [];    // 行前清单分组
const ARTICLES = {}; // 锦囊正文（含 kesong 说明、穿衣等）
```

## 2. 每日行程 day

```js
{
  n: 1, date: "2027-01-06", wd: "周二",
  title: "昆明接风 · 海埂喂鸥 · 落霞沟日落",
  route: "昆明长水机场 → 海埂大坝 → 东川红土地落霞沟",
  km: 190, drive: "约 3h30",
  stay: "红土地镇（住 1 晚）",
  ticket: "海埂大坝免费；红土地部分观景台 10—30 元",
  alt: "约 2400m", meal: "红土地农家菜",
  weather: "晴，2—16℃，清晨 0℃",
  img: "assets/hero_hongtudi.jpg",
  timeline: [
    { t: "11:30", title: "海埂大坝喂鸥", d: "看红嘴鸥、喂鸥、合影", note: "面包/鸥粮别喂太多，连拍", spot: "haigeng" },
    { t: "17:30", title: "落霞沟日落", d: "红土地最美日落机位", note: "提前 40 分钟到，f/8、ISO 100", spot: "luoxiagou" }
  ]
}
```

- `timeline[].spot` 必须能在 `DB.spots` 找到；`route` 与 `DB.segs` / `DB.nav` 的起终点一致。
- **非自驾字段映射**：`km/drive` 可改为 `traffic: "地铁+高铁，约 3.5h"`；每日 facts 里的「里程车程」改为「交通方式/耗时」，其余住宿/门票/海拔/吃/天气照旧。不要留空的 km 格子。
- 时间轴顺序按真实时间排；包含日出/日落/预约时间的要写清楚。

## 3. 景点 spot（重点，每个都要详细）

```js
{
  id: "duoyishu",               // 英文小写/下划线，路由 #/spot/duoyishu
  name: "多依树观景台",
  en: "DUOYISHU",
  area: "yuanyang",             // 对应 DB.areas 的 key
  label: "梯田日出",
  tagline: "元阳梯田看日出的第一机位",
  days: [5, 6, 7],
  img: "assets/duoyishu_1.jpg",
  gallery: ["assets/duoyishu_2.jpg", "assets/duoyishu_3.jpg"],
  facts: {
    best: "11 月—次年 3 月灌水期；日出前 40 分钟到",
    ticket: "含在元阳梯田联票内（以景区当日公告为准）",
    stay: "1.5—2 小时",
    steps: "观景台 → 村民步道 → 多依树下寨",
    alt: "约 1700—1900m",
    park: "观景台停车场 10—20 元/次，日出前最挤"
  },
  intro: ["第一段：这是哪、看什么……", "第二段：为什么值得来……", "第三段：怎么安排时间……"],
  highlights: [
    { t: "日出云海", d: "……", tip: "6:20 到占第一排，三脚架，−0.7EV", pose: "侧身倚栏看远方" },
    { t: "梯田曲线", d: "……", tip: "长焦 70—200mm 切局部", pose: "张臂背影" },
    { t: "蘑菇房村寨", d: "……", tip: "先问再拍，别怼脸", pose: "走路抓拍" },
    { t: "云雾梯田倒影", d: "……", tip: "雨后第二天早上概率高", pose: "背影眺望" }
  ],
  history: {
    lead: "导语：一句话点出这里的来历……",
    para: ["背景段 1……", "背景段 2……"],
    timeline: [
      { t: "1300 年前", d: "哈尼先民开垦梯田……" },
      { t: "为何叫多依树", d: "相传村口多依树得名……" },
      { t: "2013 年", d: "红河哈尼梯田列入世界文化遗产……" }
    ]
  },
  custom: [
    { i: "🏠", t: "蘑菇房", d: "……" },
    { i: "🌾", t: "十月年/开秧门", d: "……" },
    { i: "📷", t: "拍摄礼仪", d: "……" },
    { i: "🍲", t: "哈尼长街宴", d: "……" }
  ],
  tips: ["6:20 前到，第一排留给三脚架", "台阶有霜穿防滑鞋", "停车 10—20 元/次"],
  family: ["观景台到停车场约 300 米，老人慢走可以", "清晨 0℃，给老人备暖宝宝和保温杯"],
  nearby: ["bada", "aichun", "azhike"],
  kesong: { q: "元阳多依树观景台", tip: "日出机位在最高层平台左侧；上午顺光拍梯田倒影", note: "搜地名即可看到实拍机位" }
}
```

### 内容标准

- 每个行程里实际会去的景点都必须写全上述字段：`intro` 2—4 段、`highlights` 4—6 条、`history` 导语+背景段+≥3 条时间线、`custom` 3—4 条、`tips` 3—5 条、`family` 1—3 条、`gallery` 主图+2—4 张、`nearby` 2—4 个、`kesong`。
- 重点景点页正文合计 ≥800 个中文字符；不要百科两句话。写清“到现场怎么玩、站哪拍、为什么值得看”。
- 历史典故具体到时间、人物/民族、建筑/梯田/桥梁来历；传说标“相传”，不把传说写成信史。
- 打卡点指导现场行动：站哪、几点、怎么拍/怎么玩；有 `pose` 字段的对应姿势页里的真实姿势。
- 门票/开放时间/预约以官方或可靠来源为准；不确定写“以景区当日公告为准”，不写死错误价格。
- `img/gallery` 路径为 `assets/xxx.jpg` 且真实存在；不要热链。**每个景点至少有 1 张 `img` 主图和 1 张不同文件的 `gallery` 实拍图（重点景点 3—4 张）；禁止用 AI 图、占位图、同图裁切或跨景点复用。** 图片总量与来源清单要求见 `image-sourcing.md`（`assets/image_sources.json`）。
- 用户明确不参加的项目（如“不坐小火车只合影”）不能在门票/预算/清单里出现“买票乘坐”，只在“站台/车头合影”语境出现，并在 `facts.steps`、`highlights`、`tips` 改写清楚。

## 4. 片区 area

```js
DB.areas = {
  yuanyang: {
    id: "yuanyang", name: "元阳梯田", en: "YUANYANG", color: "#B1462A",
    lat: 23.12, lon: 102.75, days: [5, 6, 7, 8],
    tagline: "哈尼人的天空镜子，冬季灌水期看日出云海",
    img: "assets/yuanyang_hero.jpg",
    intro: ["为什么来段 1……", "为什么来段 2……"],
    play: "怎么玩、几天合适、看日出日落顺序……",
    food: ["哈尼蘸水鸡", "梯田红米饭"],
    stay: "多依树/胜村，看日出方便",
    drive: "元阳县城 → 多依树约 1h；山路多弯，天黑前到",
    spots: ["duoyishu", "bada", "aichun", "azhike"]   // 与 spot.area 双向一致
  }
};
```

`lat/lon` 用于离线 SVG 路线图投影 / 天气点坐标；片区 `spots` 与 `spot.area` 必须一致。

## 5. 路线、导航与休息补给

```js
DB.segs = [
  { a: "昆明", b: "东川红土地", km: 151, time: "2h", fee: 45,
    road: "G85→S23→红土地旅游专线", note: "最后 40km 盘山，弯多" }
];

DB.nav = [
  { day: 1, legs: [
    { from: "昆明长水机场", to: "东川红土地落霞沟",
      addr: "东川红土地镇落霞沟景区停车场", search: "东川红土地落霞沟停车场",
      km: 190, time: "3h10", fee: "过路费约 45 元",
      tip: "16:30 前到，先占落霞沟机位", uri: "https://uri.amap.com/search?keyword=..." }
  ] }
];

DB.stations = [
  { n: "长水机场高速口加油站", k: "加油", tip: "取车后先加满；24h" },
  { n: "红土地镇加油站", k: "加油", tip: "镇上唯一，晚间可能早关" }
];

DB.rests = [
  { day: 1, items: [
    { n: "嵩明服务区", k: "休息", tip: "约 50km，卫生间/便利店" },
    { n: "寻甸县城", k: "午饭", tip: "约 90km，下高速吃饭" }
  ] }
];
```

- 自驾 `addr/search` 精确到停车场/游客中心/观景台/高速出口/寨口；`stations/rests` 写可核实的服务区、加油站、休息点，不确定写“以实际路牌为准”，不编造。
- **公共交通/打车适配**：`legs` 改字段：
  ```js
  { from: "昆明南站", to: "建水站", mode: "高铁", time: "约 2h",
    addr: "昆明南站东进站口 → 建水站出站口打车约 10 分钟", search: "建水站",
    ticket: "12306 提前购票，约 70 元", pickup: "出站口网约车上车点",
    tip: "带老人少走楼梯，预留 30 分钟安检", uri: "https://uri.amap.com/search?keyword=..." }
  ```
  `DB.stations` 改为车站/机场/集散中心/打车点；`DB.rests` 改为换乘/候车/休息/打车点。**不要保留加油/租车内容**。
- 混合：每段带 `mode: "self_drive" | "public"`，页面按段渲染对应卡片。

## 6. 住宿 stay

```js
{ city: "元阳 · 多依树", day: "D5—D8", nights: 3, rooms: 4,
  area: "多依树/胜村（步行到观景台）", price: "180—380 元/间/晚",
  total: "2,160—4,560 元", tip: "选有电热毯/空调、热水稳定的；问能否代做早餐、代预约景区" }
```
`total` 用 `房间数 × 晚数` 估算并写清；页面底部给「订房 3 个要点」。

## 7. 预算 budget

- 每一项有 `{ k, min, max, note }`，分出行交通（租车/油费/过路/停车 或 机票/高铁/大巴/打车/包车）、住宿、门票、餐饮、其他。
- 两种口径可切换并存 localStorage：
  - 自驾：`8 人 2 车（实际）` vs `2 人 1 车（参考）`（按项目每人/每车公式算，不手填矛盾数）；
  - 非自驾：`全员（N 人）` vs `人均/2 人参考`。
- 固定费用单列：租车（如 900 元/辆）、机票（约 1000 元/人）、已含/不含说明。
- 门票按人头、住宿按间、车费按车/座；合计=分项之和的 min/max；人均=合计/人数（四舍五入）。
- 底部 3—5 条“怎么更省”建议。

## 8. 行前清单 CHECK

```js
const CHECK = [
  { g: "证件与预约", ic: "🪪", items: [["身份证（每人）", "住店、进景区、预约核验"], ...] },
  { g: "车辆与驾驶", ic: "🚗", items: [["驾驶证（司机）", "租车取车必备"], ...] }, // 非自驾改「交通出行」
  { g: "衣物与保暖", ic: "🧥", items: [...] },
  { g: "药品与健康", ic: "💊", items: [...] },
  { g: "摄影与数码", ic: "📷", items: [...] },
  { g: "杂项", ic: "🎒", items: [...] }
];
```
- 每项 `[标题, 说明]`；勾选写 `localStorage`（如 `yn2027_check`），刷新保持；`#ckcount` 显示 `已完成/总数`，`#ckbar` 宽度百分比，`#ckreset` 清空并 toast。
- 非自驾删除驾照/租车/加油类，替换为车票/机票/打车软件/晕车药等；用户不乘的小火车不要留“订小火车票”。

## 9. 摄影四件套数据

```js
const PHOTO = [
  { day: 6, date: "01-11", area: "元阳", items: [
    { t: "06:40—07:20", place: "多依树观景台", what: "日出+云海梯田",
      tip: "三脚架，广角+长焦都带，−0.7EV", spot: "duoyishu" }
  ] }
];

const SKILLS = [
  { id: "sunrise", name: "日出", en: "SUNRISE", img: "assets/damakan_1.jpg",
    tag: "提前 30 分钟到，蓝调到金色一次拍全",
    when: "日出前 30—40 分钟到位；查好日落日出时间和云量",
    spots: ["damakan", "duoyishu", "manghong"],
    gear: ["三脚架", "广角 16—35mm", "长焦 70—200mm"],
    steps: ["提前 40 分钟到机位……", "对天空测光……", "包围曝光……", "日出后别急着走……"],
    params: "相机：f/8—f/11，1/30—1/125s，ISO 100；手机：夜景/专业模式，锁定曝光",
    mistake: "只拍太阳不拍云和地面；前景全黑" }
  // 至少 8—10 个：sunrise / sunset / cloud(云海) / blue(蓝调) / milkyway / startrail / reflect / portrait / longlens / phone
];

const POSES = [
  { id: "solo", name: "单人", sub: "1 个人也能拍出故事感", items: [
    { id: "s01", t: "回眸看镜头", how: "身体侧 45°……手……脚……眼神……",
      use: "建水古城、和顺小巷", src: "小红书/图虫/视觉中国 等来源说明", sheet: 0, cell: 0 }
  ]},
  { id: "duo", name: "双人", sub: "……", items: [] },
  { id: "trio", name: "三人", sub: "……", items: [] },
  { id: "group", name: "多人 · 家长团", sub: "……", items: [] }
];
const POSE_TIPS = ["长辈坐/蹲前排，年轻人站后排……", /* 8 条 */];
```

- 姿势 40—50 个：单人 10—12、双人 8—12、三人 6—10、多人/家庭 10—14（基准 45 = 12/11/9/13）。每条含：编号、标题、how（手/脚/身体/眼神）、适合景点、来源、雪碧图 `sheet/cell`。
- 姿势图**真实摄影分享**，非 AI；来源真实可追溯；5 张 3×3 雪碧图（`assets/pose_sheet_1.jpg`…`_5.jpg`）或单图，详见 `photography-guide.md`。
- **全站所有图片（不止姿势）都必须在 `assets/image_sources.json` 登记来源，`ai_generated:false`；禁止 AI 绘图、占位图、热链、同图复用。**
- `PHOTO[].items[].spot` 必须存在；`SKILLS[].spots` 必须存在。

## 10. 可颂数据

- `DB.spots[].kesong = { q: "可颂搜索词", tip: "找机位提示", note: "补充说明" }`，每个景点都必须有。
- `#/kesong` 的列表直接从 `DB.spots` 映射，复制按钮用 `data-copy`，toast 提示「已复制：xxx 去可颂搜索」。
- 如实写明没有公开网页版机位深链，不编造链接。

## 11. 美食 food / 锦囊 articles / 团队

- `food`：`{ name, where, desc, img }`，6—10 样当地必吃，写清去哪吃、口味、人均/点菜提示。
- `ARTICLES`：键对应 `DB.topics[].id`，至少 5 篇：海拔与高反、自驾与山路（非自驾改公共交通）、可颂说明、预约与购票、穿衣与装备。每篇 400—800 字，有 h3/ul/callout。
- 团队页数据可按 `TRIP.transport.mode` 分支：自驾写车辆分工/司机/跟车；公共交通写交通与座位/行李/集合；其余角色、每日约定、费用分摊、照顾老人、装备、8 条规矩通用。

## 12. 地图数据 MAP_POINTS（高德与降级共用）

```js
const MAP_POINTS = [
  { id: "duoyishu", cat: "spot", name: "多依树观景台", sub: "元阳梯田 · 日出",
    desc: "……", coord: [102.75, 23.12], link: "#/spot/duoyishu",
    nav: "元阳多依树观景台", days: [6, 7], img: "assets/duoyishu_1.jpg" },
  { id: "stay_yuanyang", cat: "stay", name: "多依树/胜村住宿", sub: "D5—D8 连住 3 晚",
    desc: "……", coord: [102.76, 23.11], link: "#/stay", nav: "元阳多依树", days: [5,6,7] },
  { id: "food_yuanyang", cat: "food", name: "哈尼蘸水鸡（胜村）", sub: "当地菜",
    desc: "……", coord: [102.74, 23.10], link: "#/food", nav: "元阳胜村", days: [6] },
  { id: "fuel_hongtudi", cat: "fuel", name: "红土地镇加油站", sub: "加油",
    desc: "镇上唯一，晚间可能早关", coord: [103.04, 26.02], link: "#/nav", nav: "红土地镇加油站", days: [1,2] },
  { id: "rest_songming", cat: "rest", name: "嵩明服务区", sub: "休息/卫生间",
    desc: "……", coord: [103.08, 25.35], link: "#/nav", nav: "嵩明服务区", days: [1] }
];
```

- 类别 `cat`：`spot | stay | food | fuel | rest`；非自驾把 `fuel` 换成 `transit`（车站/机场/集散点），文案同步。
- `days` 决定按天筛选显示哪些点（当天景点 + 当晚/前一晚住宿 + 当天餐饮/交通/补给）。
- 每个景点必须有一个 `cat:"spot"` 点；住宿、餐饮、加油/交通、休息各至少覆盖主要节点。
- 坐标：高德用 GCJ-02 经纬度 `[lng, lat]`；离线 SVG 也是 `[lng, lat]` 等距圆柱投影，注意纬度越大 y 越小（上北下南）。画完核对东西南北（红土地在东川，必须在昆明北边）。

## 13. 天气数据

```js
const WX_PLACES = [
  { id: "hongtudi", name: "东川红土地", lat: 26.02, lon: 103.04, tip: "清晨 0℃ 左右，风大" },
  /* 6 个片区：红土地/弥勒/建水/元阳/景迈山/昆明，按实际路线 */
];
const WX_DAY_AREA = { 1: "hongtudi", 2: "hongtudi", 3: "mile", ... };
const WX_FALLBACK = { /* 各片区 1 月气候参考：min/max/降水/穿衣提示 */ };
```
- Open-Meteo 参数：`daily=temperature_2m_max,temperature_2m_min,precipitation_probability_max,weather_code,wind_speed_10m_max,sunrise,sunset&timezone=Asia%2FShanghai&forecast_days=16`，多片区分别请求，30 分钟缓存。
- 超过 16 天 / 请求失败 / 行程已结束 → 用 `WX_FALLBACK` 补齐，状态行注明数据源（Open-Meteo 或气候参考）与覆盖天数。
- 穿衣指数 1—5 级按体感温度映射（如 ≤0℃ 5 级严寒、0—6℃ 4 级、7—12℃ 3 级、13—18℃ 2 级、>18℃ 1 级），同时给片区建议和洋葱穿衣法。

## 14. 一致性检查清单

- 日期、天数、晚数、人数、房间数、车辆数（非自驾为 0 不展示）在首页/预算/住宿/团队/清单一致。
- 预算分项加总等于页面显示合计；人均计算正确；已确认固定费用（租车 900 元/辆、机票约 1000 元/人）写进预算。
- 每天时间轴 `spot` 都存在；`spot.days` 与每日安排对应；每个景点至少有一条 `timeline` 指向它。
- 用户明确不参加的项目（如不坐小火车）不要出现在买票/预约/预算里，只在“去合影”的语境出现。
- 所有 `assets/` 引用存在；景点数量与页面“N 个景点”一致；`MAP_POINTS` 与 `DB.spots` 一一对应。
- `PHOTO` 的 `spot`、`SKILLS.spots`、`nearby` 全部存在于 `DB.spots`；`WX_DAY_AREA` 的片区存在于 `WX_PLACES`。
