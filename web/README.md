# 动漫抽帧工具 Web 版 v2.2

这是动漫抽帧工具的 Web 版本，基于 Next.js、TailwindCSS 和 shadcn/ui 构建，提供了友好的浏览器界面来使用视频抽帧和场景关键帧提取功能。

## 🚀 快速开始（只需装 Node.js）

### 你只需要做这些：

1. **装 Node.js**
   - 去 [nodejs.org](https://nodejs.org/) 下载（选左边的 LTS 版本）
   - 一路点"下一步"安装
   - 打开命令行（Windows 按 Win+R 输入 `cmd`，Mac 按 Command+空格 输入 `terminal`）
   - 输入 `node -v` 看到版本号就装好了

2. **下载项目**，解压到电脑（比如桌面）

3. **在命令行进入 web 文件夹**：
   ```bash
   cd 你解压的位置/web
   # 比如 Windows: cd C:\Users\你的名字\Desktop\源码\web
   # 比如 Mac: cd ~/Desktop/源码/web
   ```

4. **安装依赖**（第一次要等几分钟，装完就不用了）：
   ```bash
   npm install
   ```

5. **启动网站**：
   ```bash
   npm run dev
   ```

6. **打开浏览器**访问：[http://localhost:3000](http://localhost:3000)

   看到界面就成功了！🎉

### 怎么用？

**视频抽帧**（去掉重复画面）：
- 点"视频抽帧"标签 → 选视频 → 选算法（不懂选"帧差法"）→ 点"开始处理"

**场景关键帧**（提取每个场景的代表画面）：
- 点"场景关键帧提取"标签 → 选模式 → 上传视频 → 点"开始提取"

### ✨ 功能完全实现

**这是纯前端项目，无需后端！**

✅ 所有视频处理**完全在浏览器中**完成
✅ 无需安装 Python、FFmpeg 或任何其他软件
✅ 纯 TypeScript/JavaScript 实现所有算法
✅ 支持所有原桌面版功能：
  - 帧差法抽帧
  - SSIM 算法抽帧
  - 光流法抽帧
  - 场景关键帧提取
  - 视频倒放
  - 结果下载

---

## 技术栈

- **Next.js 15**: 前端框架和服务端渲染
- **React 19**: UI 组件库
- **TailwindCSS 3**: 样式框架
- **shadcn/ui**: UI 组件库
- **TypeScript**: 类型安全
- **OpenCV.js**: 复用 Python 版中的图像处理与光流算法核心能力，在浏览器内完成抽帧与场景检测

## 功能特点

- ✅ 视频抽帧功能
  - 帧差法 (Frame Difference)
  - 结构相似性 (SSIM)
  - 光流法 (Optical Flow)
- ✅ 场景关键帧提取
  - 单文件处理
  - 批量文件处理
- ✅ 实时参数调整
- ✅ 响应式设计
- ✅ 暗色模式支持

## 安装指南

### 前置要求

1. **Node.js 18+** - [下载安装](https://nodejs.org/)
2. **Python 3.8+** - 确保已安装项目根目录的 Python 依赖
3. **FFmpeg** - 必须已安装并在系统 PATH 中

### 安装步骤

1. **进入 web 目录**

```bash
cd web
```

2. **安装依赖**

```bash
npm install
# 或
yarn install
# 或
pnpm install
```

3. **确保 Python 环境配置正确**

返回项目根目录，安装 Python 依赖：

```bash
cd ..
pip install -r requirements.txt
```

## 运行项目

### 开发模式

```bash
cd web
npm run dev
```

访问 [http://localhost:3000](http://localhost:3000) 查看应用。

### 生产构建

```bash
npm run build
npm start
```

## 项目结构

```
web/
├── src/
│   ├── app/
│   │   ├── api/                    # API 路由
│   │   │   ├── process-video/      # 视频抽帧 API
│   │   │   └── extract-keyframes/  # 关键帧提取 API
│   │   ├── globals.css             # 全局样式
│   │   ├── layout.tsx              # 根布局
│   │   └── page.tsx                # 首页
│   ├── components/
│   │   ├── ui/                     # shadcn/ui 组件
│   │   ├── frame-extraction-tab.tsx  # 视频抽帧标签页
│   │   └── scene-keyframe-tab.tsx   # 场景关键帧标签页
│   └── lib/
│       └── utils.ts                # 工具函数
├── public/                         # 静态资源
├── package.json
├── tsconfig.json
├── tailwind.config.ts
└── next.config.ts
```

## 使用说明

### 视频抽帧

1. 切换到"视频抽帧"标签页
2. 点击"选择视频"上传视频文件
3. 选择抽帧算法（帧差法/SSIM/光流法）
4. 调整算法参数
5. 点击"开始处理"

### 场景关键帧提取

1. 切换到"场景关键帧提取"标签页
2. 选择处理模式（单个文件/批量处理）
3. 上传视频文件
4. 选择输出目录
5. 调整场景检测参数
6. 点击"开始提取"

## API 端点

### POST /api/process-video

处理单个视频文件进行抽帧。

**请求参数:**
- `video`: File - 视频文件
- `algorithm`: string - 算法类型 (frame-diff | ssim | optical-flow)
- `params`: string - JSON 字符串格式的参数
- `reverse`: string - 是否倒放 (true | false)

**响应:**
```json
{
  "success": true,
  "message": "视频处理完成",
  "outputPath": "/path/to/output.mp4",
  "stdout": "处理日志..."
}
```

### POST /api/extract-keyframes

提取视频场景关键帧。

**请求参数:**
- `videos`: File[] - 视频文件数组
- `sceneThreshold`: string - 场景检测阈值
- `minSceneLength`: string - 最小场景长度
- `outputDir`: string - 输出目录

**响应:**
```json
{
  "success": true,
  "message": "关键帧提取完成",
  "results": [
    {
      "filename": "video.mp4",
      "success": true,
      "outputDir": "/path/to/output",
      "stdout": "处理日志..."
    }
  ]
}
```

## 配置说明

### 环境变量

可以在 `.env.local` 文件中配置以下变量：

```env
# Python 可执行文件路径（可选）
PYTHON_PATH=python3

# 临时文件目录（可选）
TEMP_DIR=./temp

# 最大文件上传大小
MAX_FILE_SIZE=100mb
```

### Next.js 配置

在 `next.config.ts` 中已配置：
- 服务器操作体积限制：100MB
- 支持大文件上传

## 开发说明

### 添加新的 UI 组件

使用 shadcn/ui CLI 添加组件：

```bash
npx shadcn@latest add [component-name]
```

### 修改样式主题

在 `src/app/globals.css` 中修改 CSS 变量来自定义主题颜色。

### 集成新的算法

1. 在 Python 核心代码中实现算法
2. 在 `frame-extraction-tab.tsx` 中添加 UI 控制
3. 在 `/api/process-video/route.ts` 中添加参数处理

## 故障排查

### 视频处理失败

1. 检查 Python 环境是否正确配置
2. 确认 FFmpeg 已安装
3. 查看浏览器控制台和服务器日志

### 文件上传失败

1. 检查文件大小是否超过限制（默认 100MB）
2. 确认 `temp` 目录有写入权限

### API 调用超时

- 对于大视频文件，增加 API 超时时间
- 考虑实现异步处理和进度查询机制

## 待优化功能

- [ ] 实时进度反馈（WebSocket/SSE）
- [ ] 视频预览功能
- [ ] 批量任务队列管理
- [ ] 用户设置持久化
- [ ] 处理历史记录
- [ ] 输出视频下载
- [ ] Docker 部署支持

## 部署

### Vercel 部署

1. 将项目推送到 Git 仓库
2. 在 Vercel 中导入项目
3. 配置环境变量
4. 部署

**注意**: Vercel 的 Serverless 函数有执行时间限制，大视频处理可能需要其他解决方案。

### 自托管部署

```bash
npm run build
npm start
```

使用 PM2 或其他进程管理器保持应用运行：

```bash
pm2 start npm --name "anime-frame-extractor" -- start
```

## 许可证

与主项目相同，遵循 GNU Affero General Public License v3.0

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，请在项目仓库中创建 Issue。
