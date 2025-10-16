from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFileDialog, QProgressBar, QMessageBox, QSlider, QSpinBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from core.scene_processor import SceneProcessor
import os

class SceneExtractorThread(QThread):
    """后台处理线程"""
    progress = pyqtSignal(int)  # 进度百分比
    status = pyqtSignal(str)    # 状态信息
    finished = pyqtSignal(str)  # 完成时传递输出目录
    error = pyqtSignal(str)     # 错误信息
    
    def __init__(self, video_path, output_dir, scene_threshold=30, min_scene_length=15):
        super().__init__()
        self.video_path = video_path
        self.output_dir = output_dir
        self.scene_threshold = scene_threshold
        self.min_scene_length = min_scene_length
        self.processor = SceneProcessor(
            scene_threshold, 
            min_scene_length,
            self.progress_callback  # 传递进度回调函数
        )
        
    def progress_callback(self, progress, current_frame, total_frames):
        """处理进度回调"""
        self.progress.emit(progress)
        if current_frame > 0 and total_frames > 0:
            self.status.emit(f"正在分析视频帧 {current_frame}/{total_frames}")
        
    def run(self):
        try:
            self.status.emit("开始分析视频...")
            output_dir = self.processor.process_video(
                self.video_path, 
                self.output_dir,
                scene_threshold=self.scene_threshold,
                min_scene_length=self.min_scene_length,
                progress_callback=self.progress_callback
            )
            self.status.emit("处理完成！")
            self.finished.emit(output_dir)
        except Exception as e:
            self.error.emit(str(e))

class SceneExtractorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("场景关键帧提取")
        self.setup_ui()
        
    def setup_ui(self):
        layout = QVBoxLayout()
        
        # 视频选择
        video_layout = QHBoxLayout()
        self.video_label = QLabel("未选择视频")
        self.video_btn = QPushButton("选择视频")
        self.video_btn.clicked.connect(self.select_video)
        video_layout.addWidget(self.video_label)
        video_layout.addWidget(self.video_btn)
        layout.addLayout(video_layout)
        
        # 输出目录选择
        output_layout = QHBoxLayout()
        self.output_label = QLabel("未选择输出目录")
        self.output_btn = QPushButton("选择输出目录")
        self.output_btn.clicked.connect(self.select_output_dir)
        output_layout.addWidget(self.output_label)
        output_layout.addWidget(self.output_btn)
        layout.addLayout(output_layout)

        # --- 参数说明 ---
        self.param_help = QLabel(
            "<b>参数说明：</b><br>"
            "<span style='font-size:10pt;color:#666;'>"
            "场景检测阈值：数值越大，只有剧烈变化才会被判定为新场景。推荐30~50，画面变化大时可调高。<br>"
            "最小场景长度：每个场景最少包含的帧数，防止误判。推荐10~50，帧率高时可适当调大。"
            "</span>"
        )
        self.param_help.setWordWrap(True)
        layout.addWidget(self.param_help)
        # --- 参数说明结束 ---

        # --- 新增参数设置 ---
        param_layout = QHBoxLayout()
        self.threshold_label = QLabel("场景检测阈值:")
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(10, 100)
        self.threshold_slider.setValue(30)
        self.threshold_slider.setTickInterval(5)
        self.threshold_slider.setTickPosition(QSlider.TicksBelow)
        self.threshold_value = QLabel("30")
        self.threshold_slider.valueChanged.connect(lambda v: self.threshold_value.setText(str(v)))
        param_layout.addWidget(self.threshold_label)
        param_layout.addWidget(self.threshold_slider)
        param_layout.addWidget(self.threshold_value)

        self.minlen_label = QLabel("最小场景长度(帧):")
        self.minlen_spin = QSpinBox()
        self.minlen_spin.setRange(1, 1000)
        self.minlen_spin.setValue(15)
        param_layout.addWidget(self.minlen_label)
        param_layout.addWidget(self.minlen_spin)
        layout.addLayout(param_layout)
        # --- 参数设置结束 ---
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 开始按钮
        self.start_btn = QPushButton("开始提取")
        self.start_btn.clicked.connect(self.start_processing)
        layout.addWidget(self.start_btn)
        
        self.setLayout(layout)
        
    def select_video(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mkv)"
        )
        if file_path:
            self.video_path = file_path
            self.video_label.setText(file_path)  # 显示完整路径，便于排查
            
    def select_output_dir(self):
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if dir_path:
            self.output_dir = dir_path
            self.output_label.setText(dir_path)
            
    def start_processing(self):
        if not hasattr(self, 'video_path'):
            QMessageBox.warning(self, "警告", "请先选择视频文件")
            return
            
        if not hasattr(self, 'output_dir'):
            QMessageBox.warning(self, "警告", "请先选择输出目录")
            return
            
        # 禁用按钮
        self.start_btn.setEnabled(False)
        self.video_btn.setEnabled(False)
        self.output_btn.setEnabled(False)
        
        # 显示进度条
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        
        # 获取参数
        scene_threshold = self.threshold_slider.value()
        min_scene_length = self.minlen_spin.value()
        # 创建并启动处理线程
        self.thread = SceneExtractorThread(
            self.video_path, self.output_dir,
            scene_threshold=scene_threshold,
            min_scene_length=min_scene_length
        )
        self.thread.finished.connect(self.on_processing_finished)
        self.thread.error.connect(self.on_processing_error)
        self.thread.start()
        
    def on_processing_finished(self, output_dir):
        self.progress_bar.setValue(100)
        QMessageBox.information(
            self,
            "完成",
            f"关键帧提取完成！\n输出目录：{output_dir}"
        )
        self.accept()
        
    def on_processing_error(self, error_msg):
        QMessageBox.critical(self, "错误", f"处理过程中出现错误：{error_msg}")
        self.reset_ui()
        
    def reset_ui(self):
        self.start_btn.setEnabled(True)
        self.video_btn.setEnabled(True)
        self.output_btn.setEnabled(True)
        self.progress_bar.setVisible(False) 