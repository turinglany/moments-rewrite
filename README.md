# 朋友圈分享改写（Moments Rewrite）

把日常阅读的文章、长文、摘录改写成 80–160 字的简短朋友圈文案，保留你的口语化、有观点、熟人感口吻，并自动避开 AI 腔、书面腔、标题党等禁区。

---

## Skill 用途

**核心功能：** 将用户提供的文章链接、长文全文或摘录片段，改写成适合发朋友圈的短文案。

**适用场景：**

- 读完一篇文章，想转朋友圈但原文太长
- 有一段摘录或观点，想用自己的口吻分享
- 需要「结论先行、有态度、带细节」的熟人圈文案，而不是 AI 模板稿

**改写原则：**

- 保留用户本人的说话方式，不虚构原文没有的内容
- 只保留最打动用户的那一个核心点
- 严格遵守「我的禁区」清单（AI 腔、破折号、标题党、和稀泥等）
- 输出 80–160 字、一段到底，不加小标题和列表

**输出结构：** 第一句亮观点 → 中间 1–2 句给细节支撑 → 最后一句留钩子或情绪

**后续衔接（可选）：**

1. 调用 `content-risk-detector` 做发布前合规检测（P0/P1 必改）
2. 调用 `GZH Design Skill` 将文案扩展为公众号排版（按需）

执行顺序：改写 →（按需排版）→ 合规检测

---

## 安装方法

### 方式一：WorkBuddy 技能目录（当前环境）

Skill 已位于 WorkBuddy 技能目录，Agent 可直接加载：

```text
~/.workbuddy/skills/moments-rewrite/
```

确保目录结构完整（见下方「文件说明」），无需额外安装。

### 方式二：Cursor 个人 Skill

复制整个 `moments-rewrite` 文件夹到 Cursor 个人技能目录：

```powershell
Copy-Item -Recurse -Force `
  "$env:USERPROFILE\.workbuddy\skills\moments-rewrite" `
  "$env:USERPROFILE\.cursor\skills\moments-rewrite"
```

### 方式三：Cursor 项目 Skill

若希望在某个项目内团队共享，复制到项目根目录：

```powershell
Copy-Item -Reconcile -Force `
  "$env:USERPROFILE\.workbuddy\skills\moments-rewrite" `
  ".cursor/skills/moments-rewrite"
```

### 依赖 Skill（可选，用于完整流水线）

- `content-risk-detector` — 发布前合规检测
- `gzh-design-skill` — 公众号排版扩展

---

## 使用示例

### 示例 1：直接改写长文

**用户输入：**

> 帮我把下面这篇改成朋友圈文案：
>
> （粘贴一篇 600 字关于湖人/老詹续约争议的观点文）

**Agent 输出（约 120 字）：**

> 老詹的续约，湖人根本不急，急的是靠他吃饭的媒体。老头还有油，但已经 41 了，顶薪不可能，4000 万上下、队内第二，这笔账湖人算得明明白白。别被带节奏，能看这个老头子打球的日子，不多了。

### 示例 2：提供文章链接

**用户输入：**

> 把这篇改短一点发朋友圈：https://example.com/article/12345

Agent 会先读取原文，再按「观点 → 细节 → 钩子」结构输出最终文案。

### 示例 3：指定情绪动机

**用户输入：**

> 这篇我想吐槽一下，帮我改成朋友圈文案

Agent 会根据「吐槽」动机调整文案情绪，但仍遵守禁区清单。

### 示例 4：触发关键词

以下说法均可自动匹配本 Skill：

- 「帮我改成朋友圈文案」
- 「分享到朋友圈」
- 「把这篇改短一点发朋友圈」

### 示例 5：发布前硬指标校验

改写完成后，可用脚本做机械校验：

```powershell
# 校验文件
python scripts/check.py 文案.md

# 直接传入文本
python scripts/check.py --text "老詹的续约，湖人根本不急……"

# 从管道读取
Get-Content 文案.md | python scripts/check.py --stdin
```

任一 ERROR（感叹号超限、粗俗词、短文重复观点）则退出码为 1，需修改后再发布。

### 示例 6：完整发布流水线

```
1. moments-rewrite  → 产出朋友圈短文案
2. GZH Design Skill → （可选）扩展为公众号 HTML
3. content-risk-detector → 合规检测，P0/P1 先改再发
```

---

## 文件说明

```text
moments-rewrite/
├── SKILL.md                          # Agent 主指令：工作流、输出规格、禁区、硬指标
├── README.md                         # 本说明文档（人类阅读）
├── references/
│   └── voice-and-redlines.md         # 口吻特征 + 禁区完整清单 + 正反例
└── scripts/
    └── check.py                      # 硬指标自动校验（感叹号/粗俗词/短文重复）
```

**各文件职责：**

- **SKILL.md** — Agent 执行入口。包含改写六步工作流、口吻速查、禁区红线、硬指标、踩坑记录。一般不需要改，除非调整整体流程。
- **references/voice-and-redlines.md** — 风格基准。**要调整口吻偏好或增删禁区时，只编辑此文件即可**，SKILL.md 主体不用动。
- **scripts/check.py** — 发布前门禁脚本，校验 R1（感叹号 ≤ 1）、R2（零粗俗语言）、R3（短文不重复观点）。

---

## 隐私提醒

**1. 原文内容会进入 AI 上下文**

你粘贴的文章、链接正文、摘录片段会被发送给 AI 模型进行处理。请勿输入以下敏感信息：

- 身份证号、银行卡号、密码、验证码
- 他人隐私（未公开的真实姓名、住址、联系方式）
- 公司内部未公开文档、客户数据、商业机密
- 涉及未成年人或其他受保护群体的隐私细节

**2. 链接抓取需注意来源**

提供文章 URL 时，Agent 可能访问该链接获取正文。请确认链接来源可信，避免指向含恶意内容或需登录授权的私密页面。

**3. 改写结果不等于合规**

本 Skill 负责风格和格式，**不替代平台合规审核**。发布到朋友圈、小红书、公众号、抖音等渠道前，务必调用 `content-risk-detector` 做分级风险检测（P0/P1 命中需修改后再发）。

**4. 口吻文件含个人写作习惯**

`references/voice-and-redlines.md` 提炼自用户本人文章风格。若 Skill 目录被共享或上传，该文件可能暴露你的表达偏好和禁区设定。共享前请检查是否需要脱敏。

**5. 校验脚本在本地运行**

`scripts/check.py` 仅在本地执行，不上传文案内容。但 `--text` 参数会出现在 shell 历史记录中，敏感文案建议用文件路径方式校验。

**6. 不保存、不虚构**

Skill 要求不改动用户未授权的事实、不虚构原文没有的内容。但若原文本身含错误信息，改写后仍会保留——发布前请自行核实事实准确性。

**7. 第三方 Skill 链式调用**

完整流水线会依次加载 `content-risk-detector`、`gzh-design-skill` 等 Skill，文案内容可能在多个 Skill 间传递。使用前请确认各 Skill 的隐私策略符合你的要求。

---

## 快速参考

**硬指标（零容忍）：**

- 感叹号整篇 ≤ 1 个
- 零粗俗语言
- 短文（≤ 100 字）同一观点只说一次

**禁区速记：**

- 禁 AI 腔（首先/其次/综上所述…）
- 禁破折号「——」
- 禁标题党（震惊/重磅/不看后悔…）
- 禁无观点和稀泥、空洞升华、剧透式改写

**调整风格：** 编辑 `references/voice-and-redlines.md`，无需改 SKILL.md。

---

*Skill name: moments-rewrite · 基于 WorkBuddy / Cursor Agent Skill 规范*
