import os
import logging
from PyQt5.QtCore import QThread, pyqtSignal
from core.scene_processor import SceneProcessor

class BatchSceneProcessor(QThread):
    """处理多个视频文件的场景关键帧提取"""
    overall_progress = pyqtSignal(int)  # 总体进度百分比
    current_file_progress = pyqtSignal(int, str, int, int)  # 当前文件进度和详细信息
    file_started = pyqtSignal(str)  # 开始处理文件
    file_finished = pyqtSignal(str, str)  # 完成处理文件，包含输出路径
    file_error = pyqtSignal(str, str)  # 文件处理错误
    batch_finished = pyqtSignal()  # 批处理完成
    error = pyqtSignal(str)  # 一般错误

    def __init__(self, video_list, output_dir, scene_threshold=30, min_scene_length=15,
                 use_custom_template=False, filename_template=None):
        super().__init__()
        self.video_list = video_list
        self.output_dir = output_dir
        self.scene_threshold = scene_threshold
        self.min_scene_length = min_scene_length
        self.use_custom_template = use_custom_template
        self.filename_template = filename_template
        self._is_running = False
        self.current_processor = None
        
        logging.info(f"Batch scene processor initialized with {len(video_list)} videos")
        logging.info(f"Output dir: {output_dir}, threshold: {scene_threshold}, min_length: {min_scene_length}")
        if use_custom_template:
            logging.info(f"Using custom filename template: {filename_template}")

    def stop(self):
        """请求停止批处理"""
        self._is_running = False
        logging.info("Batch scene processing stop requested.")

    def run(self):
        """执行批量处理循环"""
        self._is_running = True
        total_files = len(self.video_list)
        if total_files == 0:
            logging.warning("Batch scene extraction run called with empty video list.")
            self.batch_finished.emit()
            return

        files_processed_info = []  # 存储每个文件的结果

        try:
            if not os.path.isdir(self.output_dir):
                os.makedirs(self.output_dir)
                logging.info(f"Created batch output directory: {self.output_dir}")

            for i, video_path in enumerate(self.video_list):
                if not self._is_running:
                    logging.info("Batch scene processing stopped externally.")
                    break

                base_filename = os.path.basename(video_path)
                video_name = os.path.splitext(base_filename)[0]
                
                logging.info(f"Batch scene: Starting file {i+1}/{total_files}: {base_filename}")
                self.file_started.emit(base_filename)

                # 处理单个视频文件的场景关键帧提取
                try:
                    # 处理单个文件
                    video_output_dir = self.process_file(video_path)
                    
                    # 处理成功，发出信号
                    self.file_finished.emit(base_filename, video_output_dir)
                    files_processed_info.append({
                        'filename': base_filename,
                        'status': 'success',
                        'output_dir': video_output_dir
                    })

                except Exception as e:
                    # 处理失败，发出错误信号
                    error_message = str(e)
                    logging.error(f"Error processing {base_filename}: {error_message}")
                    self.file_error.emit(base_filename, error_message)
                    files_processed_info.append({
                        'filename': base_filename,
                        'status': 'error',
                        'message': error_message
                    })

                # 更新整体进度
                overall_p = int(((i + 1) / total_files) * 100)
                self.overall_progress.emit(overall_p)

            # 批处理完成
            if self._is_running:
                logging.info("Batch scene processing completed.")
            else:
                logging.info("Batch scene processing cancelled before completion.")

        except OSError as e:
            error_msg = f"批量场景提取时发生文件/目录错误: {e}"
            logging.exception(error_msg)
            self.error.emit(error_msg)
        except Exception as e:
            error_msg = f"批量场景提取时发生意外错误: {e}"
            logging.exception(error_msg)
            self.error.emit(error_msg)
        finally:
            self.batch_finished.emit()  # 发出完成信号

    def process_file(self, video_path):
        """处理单个文件"""
        try:
            processor = SceneProcessor(
                scene_threshold=self.scene_threshold,
                min_scene_length=self.min_scene_length,
                progress_callback=lambda progress, current_frame, total_frames: self.update_progress(progress, current_frame, total_frames, os.path.basename(video_path))
            )
            
            # 获取视频名称
            video_name = os.path.basename(video_path)
            output_dir = processor.process_video(
                video_path, 
                self.output_dir,
                use_custom_template=self.use_custom_template,
                filename_template=self.filename_template
            )
            
            return output_dir
            
        except Exception as e:
            logging.error(f"批量处理视频时出错: {video_path} - {e}")
            import traceback
            traceback.print_exc()
            raise

    def update_progress(self, progress, current_frame, total_frames, filename):
        """更新当前文件的处理进度"""
        self.current_file_progress.emit(progress, filename, current_frame, total_frames) 