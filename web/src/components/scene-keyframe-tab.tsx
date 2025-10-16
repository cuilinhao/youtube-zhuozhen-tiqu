"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Slider } from "@/components/ui/slider"
import { Progress } from "@/components/ui/progress"
import { Upload, Play, Trash2, FolderOpen } from "lucide-react"
import { extractFrames } from "@/lib/video/video-utils"
import { extractSceneKeyframes, exportAllKeyframes } from "@/lib/video/algorithms/scene-detection"

export default function SceneKeyframeTab() {
  const [selectedFiles, setSelectedFiles] = useState<File[]>([])
  const [outputDir, setOutputDir] = useState<string>("")
  const [outputDirHandle, setOutputDirHandle] = useState<any>(null)
  const [isProcessing, setIsProcessing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [sceneThreshold, setSceneThreshold] = useState(30)
  const [minSceneLength, setMinSceneLength] = useState(10)
  const [mode, setMode] = useState<"single" | "batch">("single")

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const filesArray = Array.from(e.target.files)
      if (mode === "single") {
        setSelectedFiles([filesArray[0]])
      } else {
        setSelectedFiles(prev => [...prev, ...filesArray])
      }
    }
  }

  const removeFile = (index: number) => {
    setSelectedFiles(prev => prev.filter((_, i) => i !== index))
  }

  const clearFiles = () => {
    setSelectedFiles([])
  }

  const handleSelectDirectory = async () => {
    try {
      if ('showDirectoryPicker' in window) {
        const dirHandle = await (window as any).showDirectoryPicker({
          mode: 'readwrite'
        })
        setOutputDirHandle(dirHandle)
        setOutputDir(dirHandle.name)
      } else {
        alert("您的浏览器不支持文件夹选择功能。\n请使用 Chrome 86+ 或 Edge 86+ 浏览器。")
      }
    } catch (error: any) {
      if (error.name !== 'AbortError') {
        console.error("选择目录失败:", error)
        alert(`选择目录失败: ${error.message}`)
      }
    }
  }

  const saveKeyframesToDirectory = async (keyframes: any[], prefix: string) => {
    if (!outputDirHandle) {
      // 如果没有选择目录，使用 ZIP 下载
      await exportAllKeyframes(keyframes, prefix)
      return
    }

    // 保存到用户选择的目录
    for (const keyframe of keyframes) {
      const canvas = document.createElement('canvas')
      const ctx = canvas.getContext('2d')

      if (!ctx) continue

      canvas.width = keyframe.frame.width
      canvas.height = keyframe.frame.height
      ctx.putImageData(keyframe.frame, 0, 0)

      // 转换为 Blob
      const blob = await new Promise<Blob | null>((resolve) => {
        canvas.toBlob((blob) => resolve(blob), 'image/jpeg', 0.9)
      })

      if (blob) {
        const filename = `${prefix}_scene_${String(keyframe.sceneIndex).padStart(3, '0')}_frame_${keyframe.frameIndex}.jpg`

        // 创建文件并写入
        const fileHandle = await outputDirHandle.getFileHandle(filename, { create: true })
        const writable = await fileHandle.createWritable()
        await writable.write(blob)
        await writable.close()
      }
    }
  }

  const handleProcess = async () => {
    if (selectedFiles.length === 0) return
    if (!outputDirHandle) {
      alert("请先选择输出文件夹！")
      return
    }

    setIsProcessing(true)
    setProgress(0)

    try {
      for (let fileIndex = 0; fileIndex < selectedFiles.length; fileIndex++) {
        const file = selectedFiles[fileIndex]
        const baseProgress = (fileIndex / selectedFiles.length) * 100
        const fileProgressScale = 100 / selectedFiles.length

        // 提取所有帧（每秒5帧用于场景检测）
        setProgress(baseProgress)
        const frames = await extractFrames(file, 1, (p) => {
          setProgress(baseProgress + p * 0.5 * fileProgressScale)
        })

        if (frames.length === 0) {
          alert(`${file.name}: 无法提取帧`)
          continue
        }

        // 提取场景关键帧
        const keyframes = await extractSceneKeyframes(
          frames,
          {
            threshold: sceneThreshold,
            minSceneLength: minSceneLength,
          },
          (p) => {
            setProgress(baseProgress + (50 + p * 0.4) * fileProgressScale)
          }
        )

        if (keyframes.length === 0) {
          alert(`${file.name}: 未检测到场景变化，请降低阈值后重试`)
          continue
        }

        console.log(`${file.name}: 提取了 ${frames.length} 帧，检测到 ${keyframes.length} 个场景`)

        // 导出关键帧到用户选择的目录
        const prefix = file.name.replace(/\.[^/.]+$/, "")
        await saveKeyframesToDirectory(keyframes, prefix)

        setProgress(baseProgress + fileProgressScale)

        alert(`${file.name}: 成功提取 ${keyframes.length} 个关键帧！\n图片已保存到文件夹: ${outputDir}`)
      }

      if (selectedFiles.length > 1) {
        alert(`批量处理完成！共处理 ${selectedFiles.length} 个文件\n所有图片已保存到: ${outputDir}`)
      }
    } catch (error: any) {
      console.error("处理失败:", error)
      alert(`处理失败: ${error.message}`)
    } finally {
      setIsProcessing(false)
      setProgress(100)
    }
  }

  return (
    <div className="space-y-6">
      {/* 模式选择 */}
      <Card>
        <CardHeader>
          <CardTitle>处理模式</CardTitle>
          <CardDescription>选择单个文件或批量处理</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex gap-4">
            <Button
              variant={mode === "single" ? "default" : "outline"}
              onClick={() => {
                setMode("single")
                setSelectedFiles(selectedFiles.slice(0, 1))
              }}
              className="flex-1"
            >
              单个文件处理
            </Button>
            <Button
              variant={mode === "batch" ? "default" : "outline"}
              onClick={() => setMode("batch")}
              className="flex-1"
            >
              批量文件处理
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* 文件选择 */}
      <Card>
        <CardHeader>
          <CardTitle>选择视频文件</CardTitle>
          <CardDescription>
            {mode === "single" ? "选择一个视频文件进行处理" : "添加多个视频文件进行批量处理"}
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center gap-4">
            <input
              type="file"
              id="scene-video-upload"
              accept="video/*"
              multiple={mode === "batch"}
              onChange={handleFileChange}
              className="hidden"
            />
            <Button
              variant="outline"
              onClick={() => document.getElementById("scene-video-upload")?.click()}
            >
              <Upload className="w-4 h-4 mr-2" />
              {mode === "single" ? "选择视频" : "添加视频"}
            </Button>

            {mode === "batch" && selectedFiles.length > 0 && (
              <Button variant="ghost" size="sm" onClick={clearFiles}>
                <Trash2 className="w-4 h-4 mr-2" />
                清空列表
              </Button>
            )}
          </div>

          {selectedFiles.length > 0 && (
            <div className="space-y-2">
              <Label>已选择的文件 ({selectedFiles.length})</Label>
              <div className="border rounded-md p-2 max-h-48 overflow-y-auto">
                {selectedFiles.map((file, index) => (
                  <div key={index} className="flex items-center justify-between py-2 px-3 hover:bg-muted rounded-sm">
                    <span className="text-sm truncate flex-1">{file.name}</span>
                    {mode === "batch" && (
                      <Button variant="ghost" size="sm" onClick={() => removeFile(index)}>
                        <Trash2 className="w-4 h-4" />
                      </Button>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </CardContent>
      </Card>

      {/* 输出文件夹 */}
      <Card>
        <CardHeader>
          <CardTitle>输出文件夹</CardTitle>
          <CardDescription>选择关键帧保存的位置（需要 Chrome 86+ 或 Edge 86+ 浏览器）</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <input
              type="text"
              placeholder="点击右侧按钮选择输出文件夹..."
              value={outputDir}
              readOnly
              className="flex-1 h-10 rounded-md border border-input bg-background px-3 py-2 text-sm"
            />
            <Button variant="outline" onClick={handleSelectDirectory}>
              <FolderOpen className="w-4 h-4 mr-2" />
              选择文件夹
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* 参数设置 */}
      <Card>
        <CardHeader>
          <CardTitle>参数设置</CardTitle>
          <CardDescription>调整场景检测的敏感度和最小长度</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label>场景检测阈值</Label>
              <span className="text-sm text-muted-foreground">{sceneThreshold}</span>
            </div>
            <Slider
              value={[sceneThreshold]}
              onValueChange={([value]) => setSceneThreshold(value)}
              min={10}
              max={100}
              step={1}
            />
            <p className="text-xs text-muted-foreground">
              决定场景变化的敏感度。数值越大，只有剧烈变化才会被判定为新场景。推荐 30-50。
            </p>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <Label>最小场景长度 (帧)</Label>
              <span className="text-sm text-muted-foreground">{minSceneLength}</span>
            </div>
            <Slider
              value={[minSceneLength]}
              onValueChange={([value]) => setMinSceneLength(value)}
              min={5}
              max={100}
              step={1}
            />
            <p className="text-xs text-muted-foreground">
              每个场景最少包含的帧数，防止误判。推荐 10-50，帧率高时可适当调大。
            </p>
          </div>
        </CardContent>
      </Card>

      {/* 处理按钮和进度 */}
      <Card>
        <CardContent className="pt-6 space-y-4">
          <Button
            onClick={handleProcess}
            disabled={selectedFiles.length === 0 || !outputDirHandle || isProcessing}
            className="w-full"
            size="lg"
          >
            <Play className="w-4 h-4 mr-2" />
            {isProcessing
              ? "提取中..."
              : mode === "single"
              ? "开始提取"
              : "开始批量处理"}
          </Button>

          {!outputDirHandle && selectedFiles.length > 0 && (
            <p className="text-sm text-orange-600 text-center">
              ⚠️ 请先选择输出文件夹
            </p>
          )}

          {isProcessing && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>处理进度</span>
                <span>{progress}%</span>
              </div>
              <Progress value={progress} />
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
