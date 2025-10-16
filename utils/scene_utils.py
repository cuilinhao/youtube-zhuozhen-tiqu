import os
from datetime import datetime

class SceneUtils:
    @staticmethod
    def get_video_name(video_path):
        """从视频路径中提取视频名称（不含扩展名）"""
        return os.path.splitext(os.path.basename(video_path))[0]
    
    @staticmethod
    def generate_output_dir(base_dir, video_name):
        """生成新的输出目录
        格式：{base_dir}/{video_name}_frames_{timestamp}/
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_dir = os.path.join(base_dir, f"{video_name}_frames_{timestamp}")
        os.makedirs(output_dir, exist_ok=True)
        return output_dir
    
    @staticmethod
    def normalize_filename(video_name, scene_index, frame_type, timestamp):
        """规范化文件名
        格式：{video_name}_scene_{scene_index:03d}_{frame_type}_{timestamp}.jpg
        例如：my_video_scene_001_start_00_01_23.jpg
        """
        return f"{video_name}_scene_{scene_index:03d}_{frame_type}_{timestamp}.jpg"
    
    @staticmethod
    def format_timestamp(seconds):
        """将秒数转换为时间戳格式 (HH_MM_SS)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        seconds = int(seconds % 60)
        return f"{hours:02d}_{minutes:02d}_{seconds:02d}"
    
    @staticmethod
    def custom_filename(template, video_name, scene_index, frame_type, timestamp):
        """使用自定义模板生成文件名
        
        可用的变量:
        - {video_name}: 视频文件名（不含扩展名）
        - {scene}: 场景序号（数字）
        - {scene_3d}: 场景序号（三位数，例如001）
        - {type}: 帧类型（start/end）
        - {timestamp}: 时间戳（格式为HH_MM_SS）
        - {hours}: 小时数（两位数）
        - {minutes}: 分钟数（两位数）
        - {seconds}: 秒数（两位数）
        - {date}: 当前日期（格式为YYYYMMDD）
        - {time}: 当前时间（格式为HHMMSS）
        
        默认模板格式: {video_name}_scene_{scene_3d}_{type}_{timestamp}.jpg
        """
        # 获取时间组件
        hours = int(timestamp // 3600)
        minutes = int((timestamp % 3600) // 60)
        secs = int(timestamp % 60)
        
        # 当前日期和时间
        current_datetime = datetime.now()
        current_date = current_datetime.strftime("%Y%m%d")
        current_time = current_datetime.strftime("%H%M%S")
        
        # 准备替换变量
        replacements = {
            '{video_name}': video_name,
            '{scene}': str(scene_index),
            '{scene_3d}': f"{scene_index:03d}",
            '{type}': frame_type,
            '{timestamp}': f"{hours:02d}_{minutes:02d}_{secs:02d}",
            '{hours}': f"{hours:02d}",
            '{minutes}': f"{minutes:02d}",
            '{seconds}': f"{secs:02d}",
            '{date}': current_date,
            '{time}': current_time
        }
        
        # 应用替换
        filename = template
        for key, value in replacements.items():
            filename = filename.replace(key, value)
        
        # 确保文件名有扩展名
        if not filename.lower().endswith('.jpg'):
            filename += '.jpg'
            
        return filename 