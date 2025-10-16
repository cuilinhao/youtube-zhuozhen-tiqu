import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim
from utils.scene_utils import SceneUtils
import os
import sys
import shutil
import tempfile
import string
import random
import subprocess
import time
import re
from PIL import Image

class SceneProcessor:
    def __init__(self, scene_threshold=30, min_scene_length=15, progress_callback=None):
        self.scene_threshold = scene_threshold  # 场景检测阈值
        self.min_scene_length = min_scene_length  # 最小场景长度（帧数）
        self.progress_callback = progress_callback  # 进度回调函数
        
        # 检查并设置ffmpeg路径
        self.check_ffmpeg()
        
    def check_ffmpeg(self):
        """检查ffmpeg是否可用，如果不可用则尝试设置路径"""
        try:
            # 尝试查找系统ffmpeg
            subprocess.run(['ffmpeg', '-version'], 
                          stdout=subprocess.PIPE, 
                          stderr=subprocess.PIPE, 
                          check=True)
            print("系统ffmpeg已找到")
        except (subprocess.SubprocessError, FileNotFoundError):
            # 尝试使用固定路径
            ffmpeg_path = "C:\\ffmpeg\\ffmpeg-7.1.1-essentials_build\\bin"
            if os.path.exists(os.path.join(ffmpeg_path, "ffmpeg.exe")):
                print(f"使用固定路径找到ffmpeg: {ffmpeg_path}")
                # 临时添加到PATH环境变量
                os.environ["PATH"] = os.environ["PATH"] + os.pathsep + ffmpeg_path
                # 设置OpenCV的ffmpeg路径
                cv2.setUseOptimized(True)
            else:
                print("警告: 未找到ffmpeg，视频处理功能可能受限")

    def _safe_video_path(self, video_path):
        """如路径包含中文、空格或特殊字符，自动复制到临时英文路径，返回新路径和是否为临时文件"""
        # 因为路径不安全导致的问题，直接返回原始路径，不尝试复制
        # 原因可能是权限不足、磁盘空间不足或者其他I/O问题
        # 我们直接使用原始路径，依赖于OpenCV处理非ASCII路径的能力
        return os.path.normpath(os.path.abspath(video_path)), False
        
        # 以下代码已禁用
        """
        video_path = os.path.normpath(os.path.abspath(video_path))
        # 检查是否包含非ascii字符或特殊字符
        unsafe = False
        try:
            video_path.encode('ascii')
        except UnicodeEncodeError:
            unsafe = True
        if any(c in video_path for c in [' ', '(', ')', '[', ']', '{', '}', '!', '@', '#', '$', '%', '^', '&', '=', '+', ';', ',', '`', "'", '"']):
            unsafe = True
        if not unsafe:
            return video_path, False
        # 需要影子拷贝
        # 使用用户目录下的临时目录
        temp_dir = os.path.expanduser("~")
        tmp_dir = os.path.join(temp_dir, "temp_frame_extract")
        os.makedirs(tmp_dir, exist_ok=True)
        rand_str = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
        ext = os.path.splitext(video_path)[1]
        tmp_path = os.path.join(tmp_dir, f'tmp_{rand_str}{ext}')
        shutil.copy2(video_path, tmp_path)
        return tmp_path, True
        """

    def detect_scenes(self, video_path):
        """检测视频中的场景变化
        返回场景边界列表，每个元素为 (start_frame, end_frame)
        """
        if not os.path.exists(video_path):
            raise ValueError(f"视频文件不存在: {video_path}")
            
        video_path = os.path.normpath(os.path.abspath(video_path))
        
        # 使用OpenCV直接提取帧进行处理，避免调用ffmpeg
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"无法打开视频文件: {video_path}")
            
            # 获取视频帧数
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            fps = cap.get(cv2.CAP_PROP_FPS)
            
            if total_frames <= 0:
                total_frames = 1000  # 假设一个合理值
                
            if fps <= 0:
                fps = 25.0  # 使用默认帧率
                
            print(f"视频信息: 总帧数={total_frames}, 帧率={fps}")
            
            # 初始化
            scenes = []
            prev_frame = None
            scene_start = 0
            
            # 设置采样间隔 (每秒1帧)
            frame_interval = max(1, int(fps))
            
            # 初始进度
            if self.progress_callback:
                self.progress_callback(5, 0, total_frames)
            
            # 逐帧处理
            frame_idx = 0
            while True:
                # 更新进度
                if self.progress_callback and total_frames > 0:
                    progress = 5 + int(frame_idx * 70 / total_frames)
                    self.progress_callback(progress, frame_idx, total_frames)
                
                # 设置帧位置并读取
                cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx)
                ret, frame = cap.read()
                if not ret:
                    break
                
                # 转为灰度图
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                
                # 与上一帧比较
                if prev_frame is not None:
                    # 计算帧间差异
                    diff = cv2.absdiff(gray, prev_frame)
                    diff_mean = np.mean(diff)
                    
                    # 如果差异大于阈值且距离上一个场景足够远，认为是新场景
                    if diff_mean > self.scene_threshold and (frame_idx - scene_start) >= self.min_scene_length:
                        scenes.append((scene_start, frame_idx))
                        scene_start = frame_idx
                
                prev_frame = gray
                frame_idx += frame_interval
                
                # 如果已经到达或接近视频末尾，退出循环
                if frame_idx >= total_frames:
                    break
            
            # 添加最后一个场景
            if frame_idx - scene_start >= self.min_scene_length:
                scenes.append((scene_start, frame_idx))
            
            # 关闭视频
            cap.release()
            
            # 更新进度
            if self.progress_callback:
                self.progress_callback(75, total_frames, total_frames)
            
            if not scenes:
                print("警告: 未检测到任何场景")
                
            return scenes
            
        except Exception as e:
            print(f"场景检测出错: {e}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"场景检测失败: {e}")

    def extract_keyframes(self, video_path, scenes):
        """提取每个场景的首尾关键帧"""
        if not os.path.exists(video_path):
            raise ValueError(f"视频文件不存在: {video_path}")
            
        video_path = os.path.normpath(os.path.abspath(video_path))
        
        # 直接使用OpenCV提取关键帧
        try:
            cap = cv2.VideoCapture(video_path)
            if not cap.isOpened():
                raise ValueError(f"无法打开视频文件: {video_path}")
            
            # 获取帧率
            fps = cap.get(cv2.CAP_PROP_FPS)
            if fps <= 0:
                fps = 25.0  # 默认帧率
                
            print(f"视频帧率: {fps} fps")
            
            keyframes = []
            
            # 为每个场景提取首尾关键帧
            for scene_idx, (start_frame, end_frame) in enumerate(scenes, 1):
                # 提取开始帧
                cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
                ret, start_frame_img = cap.read()
                if ret:
                    start_time = start_frame / fps
                    keyframes.append({
                        'scene_index': scene_idx,
                        'frame_type': 'start',
                        'frame': start_frame_img,
                        'timestamp': start_time
                    })
                else:
                    print(f"警告: 无法读取场景 {scene_idx} 的开始帧")
                
                # 提取结束帧
                if end_frame > start_frame + 1:  # 确保结束帧不同于开始帧
                    cap.set(cv2.CAP_PROP_POS_FRAMES, end_frame - 1)
                    ret, end_frame_img = cap.read()
                    if ret:
                        end_time = (end_frame - 1) / fps
                        keyframes.append({
                            'scene_index': scene_idx,
                            'frame_type': 'end',
                            'frame': end_frame_img,
                            'timestamp': end_time
                        })
                    else:
                        print(f"警告: 无法读取场景 {scene_idx} 的结束帧")
            
            # 关闭视频
            cap.release()
            
            return keyframes
            
        except Exception as e:
            print(f"提取关键帧出错: {e}")
            import traceback
            traceback.print_exc()
            raise ValueError(f"提取关键帧失败: {e}")

    def save_keyframes(self, keyframes, output_dir, video_name, use_custom_template=False, filename_template=None):
        """保存关键帧到指定目录
        
        参数:
            keyframes: 关键帧列表
            output_dir: 输出目录
            video_name: 视频名称
            use_custom_template: 是否使用自定义模板
            filename_template: 自定义文件命名模板
        """
        print(f"开始保存关键帧，输出目录: {output_dir}")
        print(f"关键帧数量: {len(keyframes)}")
        
        # 确保输出目录存在
        try:
            os.makedirs(output_dir, exist_ok=True)
            print(f"输出目录已创建/确认: {output_dir}")
        except Exception as e:
            print(f"创建输出目录失败: {str(e)}")
            return
        
        for i, keyframe in enumerate(keyframes, 1):
            try:
                # 根据是否使用自定义模板生成文件名
                if use_custom_template and filename_template:
                    filename = SceneUtils.custom_filename(
                        filename_template,
                        video_name,
                        keyframe['scene_index'],
                        keyframe['frame_type'],
                        keyframe['timestamp']
                    )
                else:
                    # 使用默认文件命名格式
                    filename = SceneUtils.normalize_filename(
                        video_name,
                        keyframe['scene_index'],
                        keyframe['frame_type'],
                        SceneUtils.format_timestamp(keyframe['timestamp'])
                    )
                
                # 保存图片
                output_path = os.path.join(output_dir, filename)
                print(f"正在保存第 {i}/{len(keyframes)} 帧: {filename}")
                print(f"完整路径: {output_path}")
                
                # 检查帧数据是否有效
                if keyframe['frame'] is None:
                    print(f"警告: 第 {i} 帧数据为空")
                    continue
                    
                # 检查帧的尺寸和类型
                print(f"帧尺寸: {keyframe['frame'].shape}")
                print(f"帧类型: {keyframe['frame'].dtype}")
                
                # 尝试保存图片
                try:
                    # 确保帧数据是uint8类型
                    if keyframe['frame'].dtype != np.uint8:
                        print(f"转换帧数据类型从 {keyframe['frame'].dtype} 到 uint8")
                        keyframe['frame'] = keyframe['frame'].astype(np.uint8)
                    
                    # 确保帧数据是3通道的
                    if len(keyframe['frame'].shape) == 2:
                        print("转换单通道帧到3通道")
                        keyframe['frame'] = cv2.cvtColor(keyframe['frame'], cv2.COLOR_GRAY2BGR)
                    
                    # 保存图片
                    success = cv2.imwrite(output_path, keyframe['frame'])
                    if success:
                        print(f"成功保存: {filename}")
                    else:
                        print(f"保存失败: {filename}")
                        # 尝试使用PIL保存
                        try:
                            img = Image.fromarray(cv2.cvtColor(keyframe['frame'], cv2.COLOR_BGR2RGB))
                            img.save(output_path)
                            print(f"使用PIL成功保存: {filename}")
                        except Exception as pil_error:
                            print(f"PIL保存也失败: {str(pil_error)}")
                            
                except Exception as save_error:
                    print(f"保存图片时出错: {str(save_error)}")
                    import traceback
                    traceback.print_exc()
                    
            except Exception as e:
                print(f"处理第 {i} 帧时出错: {str(e)}")
                import traceback
                traceback.print_exc()

    def process_video(self, video_path, output_dir, scene_threshold=None, min_scene_length=None, progress_callback=None, use_custom_template=False, filename_template=None):
        """处理视频并保存关键帧"""
        # 设置进度回调
        if progress_callback:
            self.progress_callback = progress_callback
            
        # 初始进度
        if self.progress_callback:
            self.progress_callback(0, 0, 100)
            
        # 获取视频名称
        video_name = SceneUtils.get_video_name(video_path)
        
        # 生成输出目录
        output_dir = SceneUtils.generate_output_dir(output_dir, video_name)
        
        # 支持参数动态传递
        if scene_threshold is not None:
            self.scene_threshold = scene_threshold
        if min_scene_length is not None:
            self.min_scene_length = min_scene_length
            
        # 更新进度到10%
        if self.progress_callback:
            self.progress_callback(10, 0, 100)
            
        # 检测场景
        scenes = self.detect_scenes(video_path)
        
        # 更新进度到80%
        if self.progress_callback:
            self.progress_callback(80, 0, 100)
            
        # 提取关键帧
        keyframes = self.extract_keyframes(video_path, scenes)
        
        # 更新进度到90%
        if self.progress_callback:
            self.progress_callback(90, 0, 100)
            
        # 保存关键帧
        self.save_keyframes(keyframes, output_dir, video_name, use_custom_template, filename_template)
        
        # 完成进度100%
        if self.progress_callback:
            self.progress_callback(100, 0, 100)
            
        return output_dir 