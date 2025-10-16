"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Slider } from "@/components/ui/slider"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Progress } from "@/components/ui/progress"
import { Upload, Play, Info, Download } from "lucide-react"
import { processVideo, downloadProcessedVideo, AlgorithmType } from "@/lib/video/video-processor"
import type { FrameDiffParams } from "@/lib/video/algorithms/frame-diff"
import type { SSIMParams } from "@/lib/video/algorithms/ssim"
import type { OpticalFlowParams } from "@/lib/video/algorithms/optical-flow"

interface AlgorithmParams {
  "frame-diff": FrameDiffParams
  ssim: SSIMParams
  "optical-flow": OpticalFlowParams
}

export default function FrameExtractionTab() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [algorithm, setAlgorithm] = useState<AlgorithmType>("frame-diff")
  const [isProcessing, setIsProcessing] = useState(false)
  const [progress, setProgress] = useState(0)
  const [stage, setStage] = useState("")
  const [reverse, setReverse] = useState(false)
  const [result, setResult] = useState<any>(null)

  const [params, setParams] = useState<AlgorithmParams>({
    "frame-diff": { threshold: 20, minArea: 500, blur: 7 },
    ssim: { threshold: 0.98, blur: 7 },
    "optical-flow": { threshold: 1.0, blur: 9 },
  })

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0])
      setResult(null)
    }
  }

  const handleProcess = async () => {
    if (!selectedFile) return

    setIsProcessing(true)
    setProgress(0)
    setStage("开始处理...")
    setResult(null)

    try {
      const processResult = await processVideo(selectedFile, {
        algorithm,
        params: params[algorithm],
        reverse,
        onProgress: (currentStage, currentProgress) => {
          setStage(currentStage)
          setProgress(currentProgress)
        },
      })

      setResult(processResult)
      setStage("处理完成！")
      setProgress(100)
    } catch (error: any) {
      console.error("处理失败:", error)
      setStage(`错误: ${error.message}`)
      alert(`处理失败: ${error.message}`)
    } finally {
      setIsProcessing(false)
    }
  }

  const handleDownload = () => {
    if (result && selectedFile) {
      downloadProcessedVideo(result, selectedFile.name, algorithm)
    }
  }

  const renderAlgorithmParams = () => {
    switch (algorithm) {
      case "frame-diff":
        return (
          <div className="space-y-6">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>阈值 (Threshold)</Label>
                <span className="text-sm text-muted-foreground">{params["frame-diff"].threshold}</span>
              </div>
              <Slider
                value={[params["frame-diff"].threshold]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    "frame-diff": { ...prev["frame-diff"], threshold: value },
                  }))
                }
                min={0}
                max={100}
                step={1}
              />
              <p className="text-xs text-muted-foreground">像素差异的敏感度，值越低越敏感。建议 10-30。</p>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>最小区域 (Min Area)</Label>
                <span className="text-sm text-muted-foreground">{params["frame-diff"].minArea}</span>
              </div>
              <Slider
                value={[params["frame-diff"].minArea]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    "frame-diff": { ...prev["frame-diff"], minArea: value },
                  }))
                }
                min={0}
                max={10000}
                step={100}
              />
              <p className="text-xs text-muted-foreground">变化区域的最小像素数。建议 100-2000。</p>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>模糊 (Blur)</Label>
                <span className="text-sm text-muted-foreground">{params["frame-diff"].blur}</span>
              </div>
              <Slider
                value={[params["frame-diff"].blur]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    "frame-diff": { ...prev["frame-diff"], blur: value % 2 === 0 ? value + 1 : value },
                  }))
                }
                min={1}
                max={51}
                step={2}
              />
              <p className="text-xs text-muted-foreground">高斯模糊核大小（奇数），用于降噪。建议 5-11。</p>
            </div>
          </div>
        )

      case "ssim":
        return (
          <div className="space-y-6">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>相似度阈值 (SSIM Threshold)</Label>
                <span className="text-sm text-muted-foreground">{params.ssim.threshold.toFixed(4)}</span>
              </div>
              <Slider
                value={[params.ssim.threshold * 10000]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    ssim: { ...prev.ssim, threshold: value / 10000 },
                  }))
                }
                min={9000}
                max={9999}
                step={1}
              />
              <p className="text-xs text-muted-foreground">
                SSIM 值低于此阈值时保留帧。值越高抽帧越保守。建议 0.97-0.99。
              </p>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>模糊 (Blur)</Label>
                <span className="text-sm text-muted-foreground">{params.ssim.blur}</span>
              </div>
              <Slider
                value={[params.ssim.blur]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    ssim: { ...prev.ssim, blur: value % 2 === 0 ? value + 1 : value },
                  }))
                }
                min={1}
                max={51}
                step={2}
              />
              <p className="text-xs text-muted-foreground">用于预处理降噪。建议 5-9。</p>
            </div>
          </div>
        )

      case "optical-flow":
        return (
          <div className="space-y-6">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>运动阈值 (Motion Threshold)</Label>
                <span className="text-sm text-muted-foreground">{params["optical-flow"].threshold.toFixed(1)}</span>
              </div>
              <Slider
                value={[params["optical-flow"].threshold * 10]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    "optical-flow": { ...prev["optical-flow"], threshold: value / 10 },
                  }))
                }
                min={1}
                max={100}
                step={1}
              />
              <p className="text-xs text-muted-foreground">
                运动幅度大于此阈值时保留帧。值越低越敏感。建议 0.5-2.0。
              </p>
            </div>

            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <Label>模糊 (Blur)</Label>
                <span className="text-sm text-muted-foreground">{params["optical-flow"].blur}</span>
              </div>
              <Slider
                value={[params["optical-flow"].blur]}
                onValueChange={([value]) =>
                  setParams(prev => ({
                    ...prev,
                    "optical-flow": { ...prev["optical-flow"], blur: value % 2 === 0 ? value + 1 : value },
                  }))
                }
                min={1}
                max={51}
                step={2}
              />
              <p className="text-xs text-muted-foreground">用于预处理降噪。建议 7-15。</p>
            </div>
          </div>
        )
    }
  }

  return (
    <div className="space-y-6">
      {/* 文件上传 */}
      <Card>
        <CardHeader>
          <CardTitle>选择视频文件</CardTitle>
          <CardDescription>支持 MP4, WebM, AVI 等常见视频格式</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex items-center gap-4">
            <input
              type="file"
              id="video-upload"
              accept="video/*"
              onChange={handleFileChange}
              className="hidden"
            />
            <Button variant="outline" onClick={() => document.getElementById("video-upload")?.click()}>
              <Upload className="w-4 h-4 mr-2" />
              选择视频
            </Button>
            {selectedFile && <span className="text-sm text-muted-foreground">{selectedFile.name}</span>}
          </div>
        </CardContent>
      </Card>

      {/* 算法选择 */}
      <Card>
        <CardHeader>
          <CardTitle>算法选择</CardTitle>
          <CardDescription>选择适合您视频类型的抽帧算法</CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <Label>抽帧算法</Label>
            <Select value={algorithm} onValueChange={(value: AlgorithmType) => setAlgorithm(value)}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="frame-diff">帧差法 (Frame Difference)</SelectItem>
                <SelectItem value="ssim">结构相似性 (SSIM)</SelectItem>
                <SelectItem value="optical-flow">光流法 (Optical Flow)</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="p-4 bg-muted rounded-lg">
            <div className="flex items-start gap-2 mb-4">
              <Info className="w-4 h-4 mt-0.5 text-muted-foreground" />
              <div className="text-sm text-muted-foreground">
                {algorithm === "frame-diff" && "帧差法：速度快，适合检测明显运动。"}
                {algorithm === "ssim" && "SSIM：模拟人眼感知，适合去除视觉上极度相似的静止帧。"}
                {algorithm === "optical-flow" &&
                  "光流法：对光照变化不敏感，适合镜头移动或精确捕捉运动。计算较慢。"}
              </div>
            </div>
            {renderAlgorithmParams()}
          </div>
        </CardContent>
      </Card>

      {/* 其他选项 */}
      <Card>
        <CardHeader>
          <CardTitle>其他选项</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center space-x-2">
            <input
              type="checkbox"
              id="reverse"
              checked={reverse}
              onChange={(e) => setReverse(e.target.checked)}
              className="w-4 h-4"
            />
            <Label htmlFor="reverse" className="cursor-pointer">
              倒放视频
            </Label>
          </div>
        </CardContent>
      </Card>

      {/* 处理按钮和进度 */}
      <Card>
        <CardContent className="pt-6 space-y-4">
          <Button
            onClick={handleProcess}
            disabled={!selectedFile || isProcessing}
            className="w-full"
            size="lg"
          >
            <Play className="w-4 h-4 mr-2" />
            {isProcessing ? "处理中..." : "开始处理"}
          </Button>

          {isProcessing && (
            <div className="space-y-2">
              <div className="flex justify-between text-sm">
                <span>{stage}</span>
                <span>{Math.round(progress)}%</span>
              </div>
              <Progress value={progress} />
            </div>
          )}

          {result && (
            <div className="space-y-4 pt-4 border-t">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <div className="text-muted-foreground">原始帧数</div>
                  <div className="font-semibold">{result.originalFrameCount}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">处理后帧数</div>
                  <div className="font-semibold">{result.processedFrameCount}</div>
                </div>
                <div>
                  <div className="text-muted-foreground">压缩率</div>
                  <div className="font-semibold">{result.compressionRatio.toFixed(2)}x</div>
                </div>
                <div>
                  <div className="text-muted-foreground">建议 Twixtor 速度</div>
                  <div className="font-semibold">{result.twixtorSpeed.toFixed(1)}%</div>
                </div>
              </div>

              <Button onClick={handleDownload} className="w-full" variant="default">
                <Download className="w-4 h-4 mr-2" />
                下载处理后的视频
              </Button>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )
}
