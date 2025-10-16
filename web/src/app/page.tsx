"use client"

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Card } from "@/components/ui/card"
import { Film, Scissors } from "lucide-react"
import FrameExtractionTab from "@/components/frame-extraction-tab"
import SceneKeyframeTab from "@/components/scene-keyframe-tab"

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-gray-100 dark:from-gray-900 dark:to-gray-800">
      <div className="container mx-auto px-4 py-8">
        {/* Header */}
        <header className="mb-8 text-center">
          <div className="flex items-center justify-center gap-3 mb-4">
            <Film className="w-10 h-10 text-primary" />
            <h1 className="text-4xl font-bold tracking-tight">动漫抽帧工具</h1>
          </div>
          <p className="text-lg text-muted-foreground">
            智能、高效、多功能的动漫视频抽帧工具 v2.2
          </p>
        </header>

        {/* Main Content */}
        <Card className="max-w-7xl mx-auto p-6">
          <Tabs defaultValue="frame-extraction" className="w-full">
            <TabsList className="grid w-full grid-cols-2 mb-6">
              <TabsTrigger value="frame-extraction" className="gap-2">
                <Scissors className="w-4 h-4" />
                视频抽帧
              </TabsTrigger>
              <TabsTrigger value="scene-keyframe" className="gap-2">
                <Film className="w-4 h-4" />
                场景关键帧提取
              </TabsTrigger>
            </TabsList>

            <TabsContent value="frame-extraction">
              <FrameExtractionTab />
            </TabsContent>

            <TabsContent value="scene-keyframe">
              <SceneKeyframeTab />
            </TabsContent>
          </Tabs>
        </Card>

        {/* Footer */}
        <footer className="mt-8 text-center text-sm text-muted-foreground">
          <p>专为动漫 AMV/MAD 创作者设计 • 支持多种抽帧算法</p>
        </footer>
      </div>
    </div>
  )
}
