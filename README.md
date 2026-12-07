# x-cover-preview

上传 X（Twitter）长文封面之前，一键预览**手机 App 真机卡片**和**电脑网页端 `5:2` 原图**的真实展示效果，排查左右切边与底部渐变遮挡，并自动生成「只收文字、满幅铺底」的 AI 改图提示词。

![X 封面多端预览与安全区工作台效果](assets/workbench-demo.png)

## 解决什么问题？

X 长文后台上传封面强制使用 **`5:2` 横幅比例**（如 `2500 × 1000`），电脑网页和手机浏览器都能看全；但到了 **手机 App 信息流卡片**：

- 顶部几乎 `0` 裁切；
- **左右两边各切掉约 `10%` 到 `11%`**，靠边的大字容易被削掉一半；
- **底部约 `68%` 到 `72%` 高度开始叠加渐变并接上 `Article` 徽章与文章标题/摘要**（整体卡片比例接近 `4:3`），底部约 `31%` 的小字和副标题会被挡住。

## 运行环境要求

**零依赖，不需要安装任何后端或复杂运行环境。**

- **核心网页 [`assets/preview.html`](assets/preview.html)**：纯单个静态 HTML 文件（原生 HTML + CSS + Canvas JS，无第三方库、无打包构建步骤）。图片全程在本地浏览器渲染，不上传任何服务器。
- **可选命令行助手 [`scripts/preview.py`](scripts/preview.py)**：仅依赖 **Python 3 标准库**（无需 `pip install`），适合命令行或 AI Agent 一键带入指定图片与标题启动。

## 快速使用

### 方式 1：直接在线使用 / 浏览器打开（推荐给普通用户）

1. 直接打开在线版：**[https://fxzer.github.io/x-cover-preview/](https://fxzer.github.io/x-cover-preview/)**（或下载仓库里的 [`assets/preview.html`](assets/preview.html) 后**双击用浏览器打开**）。
2. 点右上角 **「选图」** 或直接把封面图拖进网页任意位置（左上角会自动检查是否为 `5:2`）。
3. 在上方输入框填入文章标题，查看左侧「**手机端（真机卡片）**」与右侧「**电脑端（5:2 原图）**」对比。
4. 如需调整安全区松紧，拖动「**留白间距**」滑块（`0` 到 `100px`，默认 `30px` 对应 `1920 × 665`）。
5. 如果文字压线：
   - **让 AI 改图**：点右下角 **「复制中文改图词」**（或英文版），把**干净原图** + 复制的提示词发给 AI 重排；
   - **自己手动修图**：点右上角 **「导出标注图」** 下载带绿框和红灰警示区的纯中文参考图对照挪位置。

### 方式 2：作为 Agent Skill 安装使用

适用于 Claude Code、Antigravity、Cursor 等支持 `SKILL.md` 的 AI 编程助手：

```bash
git clone https://github.com/fxzer/x-cover-preview.git ~/.agents/skills/x-cover-preview
```

安装后在对话中直接说「预览封面」或「检查封面安全区」即可自动调用：

```bash
python3 ~/.agents/skills/x-cover-preview/scripts/preview.py "/path/to/cover.png" --title "你的文章标题"
```

不传图片路径也可直接启动空白画布：`python3 scripts/preview.py`，支持 `--port <端口>` 与 `--no-open`。

## 安全区实测基准（以 `2500 × 1000` 为例）

| 区域 | 实测占比 / 像素（默认留白 `30px`） | 说明 |
| :--- | :--- | :--- |
| **顶部边距** | `2.5%`（约 `25px`） | 手机端顶部几乎不裁，只留微弱边距即可 |
| **左右缓冲区** | 各约 `12%`（约 `290px`） | 手机端实测切掉左右各 `10.4%`，多留余量防止文字贴边 |
| **安全区范围** | 中间 `77%` 宽 × 上方 `66.5%` 高（`1920 × 665`） | 核心文字、标题、数字全部放进此区域 |
| **底部渐变区** | 底部 `31%`（约 `310px`） | 从 `72%` 高度起进入渐变与 `Article` 标题，不放关键文字 |

## 目录结构

```text
x-cover-preview/
├── README.md
├── SKILL.md                   # Agent Skill 定义与调用规范
├── index.html                 # 静态入口跳转页（方便 GitHub Pages 等托管）
├── LICENSE
├── assets/
│   ├── preview.html           # 核心预览工作台（纯静态单文件）
│   └── workbench-demo.png     # 界面效果截图
└── scripts/
    └── preview.py             # Python 3 标准库本地预览启动器
```
