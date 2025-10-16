# 动漫抽帧工具 - Web 项目迁移完成指南

## 项目概述

已成功将桌面版动漫抽帧工具迁移为现代化的 Web 应用，使用以下技术栈：

- ✅ **Next.js 15** - React 框架，支持 SSR 和 API 路由
- ✅ **TailwindCSS 3** - 实用优先的 CSS 框架
- ✅ **shadcn/ui** - 高质量的 React 组件库
- ✅ **TypeScript** - 类型安全
- ✅ **Python 核心** - 保留原有视频处理逻辑

## 项目结构

```
源码/
├── web/                          # Web 应用目录
│   ├── src/
│   │   ├── app/                  # Next.js App Router
│   │   │   ├── api/              # API 路由
│   │   │   │   ├── process-video/      # 视频抽帧 API
│   │   │   │   └── extract-keyframes/  # 场景关键帧提取 API
│   │   │   ├── globals.css       # 全局样式
│   │   │   ├── layout.tsx        # 根布局
│   │   │   └── page.tsx          # 主页面
│   │   ├── components/
│   │   │   ├── ui/               # shadcn/ui 基础组件
│   │   │   │   ├── button.tsx
│   │   │   │   ├── card.tsx
│   │   │   │   ├── tabs.tsx
│   │   │   │   ├── slider.tsx
│   │   │   │   ├── progress.tsx
│   │   │   │   ├── input.tsx
│   │   │   │   ├── label.tsx
│   │   │   │   └── select.tsx
│   │   │   ├── frame-extraction-tab.tsx    # 视频抽帧界面
│   │   │   └── scene-keyframe-tab.tsx     # 场景关键帧界面
│   │   └── lib/
│   │       └── utils.ts          # 工具函数
│   ├── public/                   # 静态资源
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   ├── components.json           # shadcn/ui 配置
│   └── README.md                 # Web 版详细文档
│
├── core/                         # Python 核心处理逻辑（保留）
│   ├── video_processor.py
│   ├── scene_processor.py
│   ├── batch_processor.py
│   └── batch_scene_processor.py
│
├── utils/                        # Python 工具函数（保留）
├── ui/                          # PyQt UI（原桌面版）
├── main.py                      # 桌面版入口
├── requirements.txt             # Python 依赖
└── README.md                    # 主项目文档
```

## 功能实现状态

### ✅ 已完成功能

1. **UI 组件库配置**
   - shadcn/ui 完整集成
   - TailwindCSS 主题配置
   - 响应式设计支持
   - 暗色模式准备

2. **视频抽帧功能**
   - 文件上传界面
   - 三种算法选择（帧差法、SSIM、光流法）
   - 实时参数调整（滑块控件）
   - 倒放选项
   - 进度显示

3. **场景关键帧提取**
   - 单文件/批量处理模式切换
   - 多文件上传管理
   - 输出目录选择
   - 参数调整界面

4. **后端 API**
   - `/api/process-video` - 视频抽帧处理
   - `/api/extract-keyframes` - 关键帧提取
   - 集成 Python 核心逻辑
   - 大文件上传支持（100MB）

### 🔄 可优化功能

1. **实时进度反馈**
   - 当前：模拟进度条
   - 建议：使用 WebSocket 或 Server-Sent Events

2. **文件下载**
   - 添加处理完成后的文件下载功能
   - 支持批量下载

3. **任务队列**
   - 实现后台任务队列
   - 支持多任务并发处理

4. **视频预览**
   - 添加处理前后对比预览
   - 在浏览器中直接播放

## 快速开始

### 1. 安装依赖

```bash
# 进入 web 目录
cd web

# 安装 Node.js 依赖
npm install
```

### 2. 确保 Python 环境

```bash
# 返回项目根目录
cd ..

# 安装 Python 依赖（如果还没有安装）
pip install -r requirements.txt
```

### 3. 启动开发服务器

```bash
cd web
npm run dev
```

访问 http://localhost:3000

### 4. 生产构建

```bash
npm run build
npm start
```

## 核心代码说明

### 前端组件

**主页面** (`src/app/page.tsx`)
- 使用 Tabs 组件实现两个功能模块切换
- 响应式布局设计

**视频抽帧组件** (`src/components/frame-extraction-tab.tsx`)
- 算法参数动态渲染
- 表单验证和状态管理
- API 调用逻辑

**场景关键帧组件** (`src/components/scene-keyframe-tab.tsx`)
- 单文件/批量模式切换
- 文件列表管理
- 批量上传处理

### API 路由

**视频处理 API** (`src/app/api/process-video/route.ts`)
```typescript
POST /api/process-video
- 接收视频文件和参数
- 调用 Python 脚本处理
- 返回处理结果
```

**关键帧提取 API** (`src/app/api/extract-keyframes/route.ts`)
```typescript
POST /api/extract-keyframes
- 支持批量视频处理
- 为每个视频创建输出目录
- 返回批量处理结果
```

## 技术亮点

### 1. 类型安全
- 全项目 TypeScript
- 严格的类型检查
- API 参数类型定义

### 2. 组件化设计
- shadcn/ui 提供高质量基础组件
- 自定义业务组件封装
- 可复用的 UI 模块

### 3. 响应式布局
- TailwindCSS 实用类
- 移动端适配
- 灵活的网格系统

### 4. 后端集成
- Next.js API Routes
- Python 子进程调用
- 文件上传和处理

## 部署建议

### 开发环境
- 本地运行 `npm run dev`
- 适合开发和测试

### 生产环境选项

#### 1. 自托管服务器
```bash
npm run build
npm start
# 或使用 PM2
pm2 start npm --name "anime-extractor" -- start
```

**优点**: 完全控制、无限制
**缺点**: 需要自己维护服务器

#### 2. Vercel 部署
```bash
vercel
```

**优点**: 自动部署、CDN 加速
**缺点**: Serverless 函数执行时间限制（10s - 60s）
**注意**: 大视频处理可能超时

#### 3. Docker 部署（推荐）
创建 Dockerfile：
```dockerfile
FROM node:18-alpine

# 安装 Python 和 FFmpeg
RUN apk add --no-cache python3 py3-pip ffmpeg

WORKDIR /app

# 复制依赖文件
COPY package*.json ./
COPY requirements.txt ./

# 安装依赖
RUN npm ci
RUN pip install -r requirements.txt

# 复制项目文件
COPY . .

# 构建
RUN npm run build

EXPOSE 3000

CMD ["npm", "start"]
```

## 下一步优化建议

### 短期优化

1. **实时进度反馈**
   - 使用 Server-Sent Events (SSE)
   - 显示实际处理进度

2. **错误处理增强**
   - 友好的错误提示
   - 详细的日志记录

3. **文件管理**
   - 处理结果下载
   - 临时文件清理

### 长期优化

1. **用户系统**
   - 用户注册登录
   - 处理历史记录
   - 个性化设置

2. **任务队列**
   - Redis + Bull 队列
   - 后台异步处理
   - 任务状态查询

3. **性能优化**
   - 视频流式处理
   - 分块上传
   - CDN 加速

4. **功能扩展**
   - 预设模板管理
   - 批量操作增强
   - 云端存储集成

## 常见问题

### Q: 如何修改最大上传文件大小？

A: 修改 `next.config.ts`:
```typescript
experimental: {
  serverActions: {
    bodySizeLimit: '500mb', // 改为你需要的大小
  },
}
```

### Q: 如何添加新的 UI 组件？

A: 使用 shadcn/ui CLI:
```bash
npx shadcn@latest add [component-name]
```

### Q: Python 脚本调用失败怎么办？

A: 检查以下几点：
1. Python 是否安装且在 PATH 中
2. 依赖包是否全部安装
3. FFmpeg 是否可用
4. 文件权限是否正确

### Q: 如何切换主题颜色？

A: 修改 `src/app/globals.css` 中的 CSS 变量

## 总结

Web 版本成功实现了桌面版的核心功能，并提供了：
- 更现代的用户界面
- 跨平台访问能力
- 更好的可维护性
- 灵活的部署选项

原有的 Python 核心处理逻辑完全保留，确保处理质量不变。Web 前端通过 API 调用这些核心功能，实现了前后端分离的现代架构。
