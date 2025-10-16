import { NextRequest, NextResponse } from "next/server"
import { writeFile, mkdir } from "fs/promises"
import { existsSync } from "fs"
import path from "path"
import { exec } from "child_process"
import { promisify } from "util"

const execAsync = promisify(exec)

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData()
    const videos = formData.getAll("videos") as File[]
    const sceneThreshold = formData.get("sceneThreshold") as string
    const minSceneLength = formData.get("minSceneLength") as string
    const outputDir = formData.get("outputDir") as string

    if (!videos || videos.length === 0) {
      return NextResponse.json({ error: "未提供视频文件" }, { status: 400 })
    }

    if (!outputDir) {
      return NextResponse.json({ error: "未提供输出目录" }, { status: 400 })
    }

    // 创建临时目录
    const tempDir = path.join(process.cwd(), "temp")
    if (!existsSync(tempDir)) {
      await mkdir(tempDir, { recursive: true })
    }

    const results = []

    // 处理每个视频文件
    for (const video of videos) {
      try {
        // 保存上传的视频
        const bytes = await video.arrayBuffer()
        const buffer = Buffer.from(bytes)
        const inputPath = path.join(tempDir, `input_${Date.now()}_${video.name}`)
        await writeFile(inputPath, buffer)

        // 为每个视频创建输出子目录
        const videoName = path.parse(video.name).name
        const videoOutputDir = path.join(outputDir, videoName)

        // 构建 Python 命令
        const pythonScript = path.join(process.cwd(), "..", "core", "scene_processor.py")
        const command = `python3 "${pythonScript}" --input "${inputPath}" --output "${videoOutputDir}" --threshold ${sceneThreshold} --min-length ${minSceneLength}`

        console.log("执行命令:", command)

        const { stdout, stderr } = await execAsync(command, {
          maxBuffer: 1024 * 1024 * 10 // 10MB buffer
        })

        if (stderr) {
          console.error(`处理 ${video.name} 时的 Python 错误:`, stderr)
        }

        console.log(`处理 ${video.name} 的 Python 输出:`, stdout)

        results.push({
          filename: video.name,
          success: true,
          outputDir: videoOutputDir,
          stdout: stdout,
        })
      } catch (error: any) {
        console.error(`处理 ${video.name} 失败:`, error)
        results.push({
          filename: video.name,
          success: false,
          error: error.message,
          stderr: error.stderr,
        })
      }
    }

    // 返回所有处理结果
    return NextResponse.json({
      success: true,
      message: "关键帧提取完成",
      results: results,
    })
  } catch (error: any) {
    console.error("API 错误:", error)
    return NextResponse.json(
      { error: "服务器错误", details: error.message },
      { status: 500 }
    )
  }
}

// 配置以支持大文件上传
export const config = {
  api: {
    bodyParser: false,
  },
}
