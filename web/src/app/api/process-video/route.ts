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
    const video = formData.get("video") as File
    const algorithm = formData.get("algorithm") as string
    const params = JSON.parse(formData.get("params") as string)
    const reverse = formData.get("reverse") === "true"

    if (!video) {
      return NextResponse.json({ error: "未提供视频文件" }, { status: 400 })
    }

    // 创建临时目录
    const tempDir = path.join(process.cwd(), "temp")
    if (!existsSync(tempDir)) {
      await mkdir(tempDir, { recursive: true })
    }

    // 保存上传的视频
    const bytes = await video.arrayBuffer()
    const buffer = Buffer.from(bytes)
    const inputPath = path.join(tempDir, `input_${Date.now()}_${video.name}`)
    await writeFile(inputPath, buffer)

    // 输出路径
    const outputPath = path.join(tempDir, `output_${Date.now()}.mp4`)

    // 构建 Python 命令
    const pythonScript = path.join(process.cwd(), "..", "core", "video_processor.py")

    // 根据算法构建参数
    let algorithmParams = ""
    switch (algorithm) {
      case "frame-diff":
        algorithmParams = `--threshold ${params.threshold} --min-area ${params.minArea} --blur ${params.blur}`
        break
      case "ssim":
        algorithmParams = `--ssim-threshold ${params.threshold} --blur ${params.blur}`
        break
      case "optical-flow":
        algorithmParams = `--motion-threshold ${params.threshold} --blur ${params.blur}`
        break
    }

    const reverseFlag = reverse ? "--reverse" : ""

    // 执行 Python 脚本
    const command = `python3 "${pythonScript}" --input "${inputPath}" --output "${outputPath}" --algorithm ${algorithm} ${algorithmParams} ${reverseFlag}`

    console.log("执行命令:", command)

    try {
      const { stdout, stderr } = await execAsync(command, {
        maxBuffer: 1024 * 1024 * 10 // 10MB buffer
      })

      if (stderr) {
        console.error("Python 错误:", stderr)
      }

      console.log("Python 输出:", stdout)

      // 返回处理结果
      return NextResponse.json({
        success: true,
        message: "视频处理完成",
        outputPath: outputPath,
        stdout: stdout,
      })
    } catch (error: any) {
      console.error("执行 Python 脚本失败:", error)
      return NextResponse.json(
        {
          error: "视频处理失败",
          details: error.message,
          stderr: error.stderr
        },
        { status: 500 }
      )
    }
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
