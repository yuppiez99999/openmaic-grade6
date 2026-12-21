# OpenMAIC 小学六年级版

基于 [THU-MAIC/OpenMAIC](https://github.com/THU-MAIC/OpenMAIC)（v1.7.0，MIT License）改造的**本地部署版 AI 互动课堂**，面向小学六年级学生与家长。

内置 **15 门六年级预置课程**（语文、数学、英语、科学、道德与法治、信息科技、综合实践），共 90 页互动课件、**180 段 AI 老师讲课语音**，打开浏览器即可上课；也可以输入任意主题，让 AI 实时生成新课程。

> 本项目已做脱敏处理：仓库中**不包含**任何 API Key、数据库密码、本地数据库或运行日志。使用前请自行创建 `.env.local` 并填入你的 DeepSeek API Key。

---

## 功能特性

- **15 门预置六年级课程**：覆盖语数英科道法信综，每门 6 页，包含学习目标、知识点讲解（老师讲解词、口诀、易错提醒）、选择题测验（带答案解析）和课后任务。
- **讲课语音**：每页讲解均配有 DeepSeek TTS 生成的普通话语音（音色 `stella`），进入课堂点击播放即可自动朗读，配合高亮与字幕。
- **语音提问（离线识别）**：支持首页与课堂内用麦克风说话提问。浏览器录音后交给**本机 faster-whisper 离线语音识别服务**转文字，不依赖 DeepSeek 余额，也不上传到第三方语音服务。
- **AI 实时生成课程**：输入任意主题（如“圆的周长与面积”），DeepSeek 自动完成大纲、内容、测验与配音。
- **六年级界面适配**：中文示例主题、首页示例快捷按钮、输入框提示均改为六年级常见课题。
- **本地数据持久化**：使用 PostgreSQL 保存课程、会话与生成任务，重启不丢失。
- **可选公网访问**：可通过内网穿透工具临时分享给他人（需自行评估 API 费用与内容安全）。

---

## 预置课程列表

| 学科 | 课程 | 页数 |
| --- | --- | --- |
| 数学 | 分数乘除法：切披萨也能学明白 | 6 |
| 数学 | 圆的周长与面积：从自行车轮子说起 | 6 |
| 数学 | 百分数：折扣、成数、税率、利率一次学明白 | 6 |
| 数学 | 比和比例：从调配果汁到地图比例尺 | 6 |
| 科学 | 太阳系与四季：地球为什么有春夏秋冬 | 6 |
| 科学 | 水的三态变化：冰、水、水蒸气是同一家人 | 6 |
| 科学 | 简单电路：点亮小灯泡的秘密 | 6 |
| 英语 | 一般现在时 vs 一般过去时 | 6 |
| 英语 | My Weekend Plan：用 be going to 说周末计划 | 6 |
| 语文 | 阅读理解：三句话概括文章主要内容 | 6 |
| 语文 | 七律·长征：跟着诗句重走长征路 | 6 |
| 语文 | 习作：把一件事写具体 | 6 |
| 道德与法治 | 网络信息安全：做聪明的数字小公民 | 6 |
| 综合实践 | 垃圾分类与环保：给垃圾找对家 | 6 |
| 信息科技 | Scratch 编程入门：做一个“小猫接苹果”小游戏 | 6 |

课程文档位于 [`preset-courses/`](preset-courses)，配套语音位于 [`public/courses/`](public/courses)。

---

## 与上游版本的主要差异

1. **六年级首页适配**
   - `lib/i18n/locales/zh-CN.json`：首页示例主题、输入框占位提示与副标题改为六年级示例。
   - `app/classic-home.tsx`：桌面端首页新增示例主题快捷按钮。
2. **预置课程与语音**
   - 新增 `preset-courses/`（15 门课程 JSON，含 `audioId` / `audioUrl` 字段）。
   - 新增 `public/courses/`（180 段 WAV 讲课语音，约 80 MB）。
   - 新增 `scripts/import-preset-courses.mjs` 一键导入脚本。
3. **语音输入（麦克风）修复**
   - `lib/hooks/use-audio-recorder.ts`：录音格式按浏览器能力自动选择（Chrome/Edge 用 `audio/webm`，Safari/iPhone 用 `audio/mp4`），修复 Safari 上因写死 `audio/webm` 导致麦克风无法使用的问题；对权限拒绝、未检测到麦克风、设备被占用、非 HTTPS 页面等错误给出明确中文提示。
   - `components/roundtable/index.tsx`：为课堂右下角麦克风按钮补充无障碍标签与悬停提示。
   - `app/api/transcription/route.ts`：语音识别余额不足时返回明确的中文提示。
   - 新增本地离线语音识别服务 `asr/asr_server.py`（faster-whisper，OpenAI Whisper 兼容接口），并在 `openmaic.yml` 中把 ASR 槽位切换到本地服务，使麦克风提问完全免费、离线可用。
4. **脱敏配置示例**
   - `configs/openmaic.grade6.example.yml`：DeepSeek 全能力配置模板（对话、TTS、ASR、OCR、联网搜索），Key 通过环境变量注入，不包含任何真实密钥。

---

## 快速开始

### 环境要求

- **Node.js ≥ 22.19.0**（上游要求）
- **pnpm 10**（`packageManager: pnpm@10.28.0`）
- **PostgreSQL**（本机安装或使用 `docker compose -f docker-compose.db.yml up -d`）
- **Python 3.10+**（用于本地离线语音识别，仅语音提问需要；不装则语音输入不可用，但文字聊天与预置课程不受影响）
- 一个可用的 **DeepSeek API Key**（[platform.deepseek.com](https://platform.deepseek.com)），用于 AI 对话、生成课程与讲课语音

### 1. 克隆与安装依赖

```bash
git clone https://github.com/<your-name>/<repo-name>.git
cd <repo-name>
pnpm install
```

> 首次 `pnpm install` 会执行 `postinstall` 构建内部 packages，需要几分钟。

### 2. 配置环境变量

复制示例文件并填写：

```bash
cp .env.example .env.local
```

`.env.local` 至少需要：

```ini
DATABASE_URL=postgresql://<user>:<password>@127.0.0.1:5432/openmaic
DEEPSEEK_API_KEY=sk-你的DeepSeekKey
```

> `.env.local` 已被 `.gitignore` 忽略，**请勿提交到仓库**。

### 3. 配置模型能力

复制脱敏模板（按需调整模型或音色）：

```bash
cp configs/openmaic.grade6.example.yml openmaic.yml
```

模板已把对话、TTS、ASR、OCR、联网搜索全部指向 DeepSeek，并锁定槽位、禁止学生在界面中修改：

```yaml
providers:
  deepseek:
    preset: deepseek
    apiKey: ${DEEPSEEK_API_KEY}
    models: [deepseek-flash, deepseek-v4-pro]
  deepseek-tts:
    preset: deepseek-tts
    apiKey: ${DEEPSEEK_API_KEY}
  deepseek-asr:
    preset: deepseek-asr
    apiKey: ${DEEPSEEK_API_KEY}
  deepseek-ocr:
    preset: deepseek-ocr
    apiKey: ${DEEPSEEK_API_KEY}
  local-asr:
    preset: openai-whisper
    baseUrl: http://127.0.0.1:9000/v1
    apiKey: local-asr
    models: [whisper-small]
slots:
  llm: deepseek:deepseek-flash
  tts: deepseek-tts
  asr: local-asr:whisper-small   # 本地 faster-whisper 离线识别
  document: deepseek-ocr
  webSearch: deepseek
  webFetch: deepseek
  image: null
  video: null
lock: all
allowUserKeys: false
```

### 4. 安装并启动本地语音识别（可选，语音提问需要）

```bash
cd asr
python -m venv venv
# Windows: venv\Scripts\python.exe -m pip install -r requirements.txt
# macOS/Linux: venv/bin/python -m pip install -r requirements.txt
venv\Scripts\python.exe -m pip install -r requirements.txt

# 启动本地 ASR 服务（127.0.0.1:9000），首次运行会自动下载 whisper-small 模型（约 460 MB）
venv\Scripts\python.exe asr_server.py
```

> 国内网络下载模型较慢时，脚本已默认使用 `HF_ENDPOINT=https://hf-mirror.com` 镜像；模型缓存在 `asr/models/`。
> 该服务只监听本机 `127.0.0.1:9000`，语音识别不消耗 DeepSeek 余额。

### 5. 初始化数据库并构建

```bash
# 启动数据库（按你的安装方式）
docker compose -f docker-compose.db.yml up -d

# 构建并启动
pnpm build
pnpm start
```

也可以开发模式运行：`pnpm dev`。默认地址：<http://localhost:3000>。

> 如果首次访问自动创建数据表，请按上游文档配置好 `DATABASE_URL`；本项目所有课程均存储在 PostgreSQL 中。

### 6. 导入 15 门预置课程

服务启动后，另开一个终端执行：

```bash
node scripts/import-preset-courses.mjs
```

脚本会把 `preset-courses/*.json` 逐门写入本地数据库，导入完成后刷新首页即可看到 15 门课程。

---

## 语音输入（麦克风）使用说明

1. 进入任意课程后，点击课堂右下角用户头像上方的**麦克风按钮**（或首页输入框旁的「语音输入」按钮）。
2. 首次使用浏览器会请求麦克风权限，请选择**允许**。
3. 对着麦克风说话，再次点击按钮结束录音，录音会上传给本机 `127.0.0.1:9000` 的 faster-whisper 服务识别（通常 2–10 秒），识别结果会自动填入或发送。
4. 注意事项：
   - 必须通过 **https 链接**或 **http://localhost** 访问，普通 http 局域网地址会被浏览器禁用麦克风。
   - 若曾点击过“拒绝”，请在浏览器地址栏左侧的站点设置中把麦克风改回“允许”，然后刷新页面。
   - Chrome / Edge / Firefox 使用 `audio/webm` 录音；Safari（含 iPhone / iPad）自动切换为 `audio/mp4`，录音后统一转为 16-bit PCM WAV 上传给本机离线 ASR 服务。
   - 语音识别走本地离线模型，**不消耗 DeepSeek 余额**；如果提示“语音识别失败，请稍后重试”，请确认本地 ASR 服务（`asr/asr_server.py`，端口 9000）已启动。
   - 语音识别内容仅在本机处理，不会上传到第三方服务。

---

## 公网访问（可选）

本项目的完整运行依赖 Node.js 22 + PostgreSQL + 本地持久化，**不适合直接部署到只支持静态站点或 Node.js 20 单进程的无状态平台**。如需临时分享给他人，可在本机服务运行的前提下使用内网穿透，例如：

```bash
# 方式一：tunnelmole（npm）
npx tunnelmole 3000

# 方式二：cloudflared 快速隧道
cloudflared tunnel --url http://127.0.0.1:3000
```

> 公网可访问期间，任何拿到链接的人都能使用「进入课堂」的 AI 生成功能并消耗你的 DeepSeek 余额，请仅在需要时开启，并注意分享范围。

---

## 目录结构（主要部分）

```text
.
├── app/                          # Next.js App Router 页面与 API
├── components/                   # 课堂、对话、设置等前端组件
├── lib/                          # 模型配置、音频、持久化、hooks 等
│   └── hooks/use-audio-recorder.ts   # 录音与麦克风错误处理（已修复兼容性）
├── preset-courses/               # 15 门预置课程 JSON + manifest
├── public/
│   └── courses/                  # 180 段预置课程讲课语音（WAV）
├── scripts/
│   └── import-preset-courses.mjs # 预置课程导入脚本
├── asr/
│   ├── asr_server.py             # 本地离线语音识别服务（faster-whisper）
│   └── requirements.txt          # ASR 依赖
├── configs/
│   └── openmaic.grade6.example.yml  # 脱敏模型配置模板
├── docs/
│   ├── UPSTREAM_README.md        # 上游英文 README 存档
│   └── UPSTREAM_README_zh.md     # 上游中文 README 存档
├── .env.example                  # 环境变量示例（不含密钥）
├── LICENSE                       # MIT License（上游）
└── README.md
```

---

## 常见问题

**1. 首页看不到预置课程？**
确认已执行 `node scripts/import-preset-courses.mjs`，且 `DATABASE_URL` 指向的数据库就是服务正在使用的数据库。

**2. 点击麦克风提示“麦克风权限被拒绝”？**
在浏览器地址栏左侧点击站点信息 → 网站设置 → 麦克风 → 允许，然后刷新页面重试。

**3. 点击麦克风提示“当前页面无法使用麦克风”？**
请使用 `http://localhost:3000` 或 https 链接访问；普通 `http://192.168.x.x:3000` 不是安全上下文，浏览器会禁用麦克风。

**4. 生成课程报错 `402 Insufficient Balance`？**
DeepSeek 账户余额不足，充值后重试即可；预置课程不消耗余额。

**5. 讲课没有声音？**
检查页面右下角是否已点击播放、浏览器标签是否静音，以及系统音量；预置语音文件位于 `public/courses/`，请确认文件完整。

**6. 语音提问一直转圈或提示“语音识别失败，请稍后重试”？**
确认本地 ASR 服务已启动：浏览器访问 <http://127.0.0.1:9000/health> 应返回 `{"status":"ok"}`；未启动时进入 `asr/` 目录运行 `asr_server.py` 即可。

**7. 课堂里向 AI 老师提问没有回应 / 提示“DeepSeek 账户余额不足”？**
课堂里 AI 老师的回答、AI 实时生成课程、讲课语音都调用 DeepSeek 接口。当 DeepSeek 账户余额 ≤ 0 时接口返回 `402 Insufficient Balance`，页面会提示“AI 老师暂时无法回答：DeepSeek 账户余额不足，请充值后重试”。到 <https://platform.deepseek.com> 充值后刷新页面即可恢复；麦克风语音转文字走本地离线识别，不受影响。

---

## 致谢与许可

- 上游项目：[THU-MAIC/OpenMAIC](https://github.com/THU-MAIC/OpenMAIC)（MIT License）
- 本仓库是基于上游 v1.7.0 的六年级本地化定制版本，遵循 [MIT License](LICENSE)。
- 预置课程内容与讲课语音由本项目使用 DeepSeek 生成，仅供学习参考；AI 生成内容可能存在错误，建议家长陪同核对。
