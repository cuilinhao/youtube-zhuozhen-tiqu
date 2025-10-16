from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QFileDialog, QProgressBar, QMessageBox, QSlider,
                             QSpinBox, QListWidget, QGroupBox, QTextEdit, QSizePolicy, QGridLayout, QCheckBox)
from PyQt5.QtCore import Qt
from core.batch_scene_processor import BatchSceneProcessor
import os
import logging
import time

class BatchSceneExtractorDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("批量场景关键帧提取")
        self.setMinimumWidth(700)
        self.setMinimumHeight(600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(10)  # 减小主布局垂直间距

        # 参数设置组
        param_group = QGroupBox("参数设置")
        param_layout = QVBoxLayout()
        param_layout.setSpacing(8)  # 减小垂直间距
        param_layout.setContentsMargins(10, 10, 10, 10)  # 设置统一边距

        # 参数说明
        param_help = QLabel(
            "<b>参数说明：</b><br>"
            "<span style='font-size:10pt;color:#666;'>"
            "场景检测阈值：数值越大，只有剧烈变化才会被判定为新场景。推荐30~50，画面变化大时可调高。<br>"
            "最小场景长度：每个场景最少包含的帧数，防止误判。推荐10~50，帧率高时可适当调大。"
            "</span>"
        )
        param_help.setWordWrap(True)
        param_layout.addWidget(param_help)

        # 使用网格布局替代水平布局
        param_grid_layout = QGridLayout()
        param_grid_layout.setSpacing(10)  # 网格间距
        param_grid_layout.setVerticalSpacing(15)  # 垂直间距稍大
        
        # 阈值设置
        self.threshold_label = QLabel("场景检测阈值:")
        self.threshold_slider = QSlider(Qt.Horizontal)
        self.threshold_slider.setRange(10, 100)
        self.threshold_slider.setValue(30)
        self.threshold_slider.setTickInterval(5)
        self.threshold_slider.setTickPosition(QSlider.TicksBelow)
        self.threshold_value = QLabel("30")
        self.threshold_value.setMinimumWidth(30)  # 设置固定宽度
        self.threshold_slider.valueChanged.connect(lambda v: self.threshold_value.setText(str(v)))
        
        # 添加到网格
        param_grid_layout.addWidget(self.threshold_label, 0, 0)
        param_grid_layout.addWidget(self.threshold_slider, 0, 1)
        param_grid_layout.addWidget(self.threshold_value, 0, 2)

        # 最小场景长度设置
        self.minlen_label = QLabel("最小场景长度(帧):")
        self.minlen_spin = QSpinBox()
        self.minlen_spin.setRange(1, 1000)
        self.minlen_spin.setValue(15)
        self.minlen_spin.setMinimumWidth(80)  # 设置合适的宽度
        
        # 添加到网格
        param_grid_layout.addWidget(self.minlen_label, 1, 0)
        param_grid_layout.addWidget(self.minlen_spin, 1, 1, 1, 2, Qt.AlignLeft)  # 左对齐
        
        # 设置列拉伸
        param_grid_layout.setColumnStretch(1, 1)  # 中间列（滑块）拉伸
        
        param_layout.addLayout(param_grid_layout)
        param_group.setLayout(param_layout)
        layout.addWidget(param_group)

        # 文件选择组
        file_group = QGroupBox("文件选择")
        file_layout = QVBoxLayout()
        file_layout.setSpacing(8)  # 减小垂直间距

        # 输出目录选择
        output_layout = QHBoxLayout()
        output_layout.setSpacing(10)  # 减小水平间距
        self.output_label = QLabel("未选择输出目录")
        self.output_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)  # 允许标签占用更多空间
        self.output_btn = QPushButton("选择输出目录")
        self.output_btn.clicked.connect(self.select_output_dir)
        output_layout.addWidget(self.output_label)
        output_layout.addWidget(self.output_btn)
        file_layout.addLayout(output_layout)

        # 视频列表组
        self.video_list = QListWidget()
        self.video_list.setMinimumHeight(120)  # 设置最小高度
        file_layout.addWidget(self.video_list)

        # 视频列表操作按钮
        video_buttons_layout = QHBoxLayout()
        video_buttons_layout.setSpacing(5)  # 减小按钮间距
        self.add_videos_button = QPushButton("添加视频")
        self.add_videos_button.clicked.connect(self.add_videos)
        self.remove_video_button = QPushButton("移除选中")
        self.remove_video_button.clicked.connect(self.remove_selected_video)
        self.clear_videos_button = QPushButton("清空列表")
        self.clear_videos_button.clicked.connect(self.clear_videos)
        video_buttons_layout.addWidget(self.add_videos_button)
        video_buttons_layout.addWidget(self.remove_video_button)
        video_buttons_layout.addWidget(self.clear_videos_button)
        file_layout.addLayout(video_buttons_layout)

        # 文件命名模板选项
        naming_group = QGroupBox("文件命名选项")
        naming_layout = QVBoxLayout()
        
        # 使用自定义模板的复选框
        self.use_custom_template_check = QCheckBox("使用自定义文件命名模板")
        self.use_custom_template_check.setChecked(self.parent().settings.get("use_custom_filename_template"))
        naming_layout.addWidget(self.use_custom_template_check)
        
        # 显示当前模板
        template_layout = QHBoxLayout()
        template_layout.addWidget(QLabel("当前模板:"))
        
        self.template_label = QLabel(self.parent().settings.get("filename_template"))
        self.template_label.setStyleSheet("background-color: #f0f0f0; padding: 5px; border-radius: 3px;")
        template_layout.addWidget(self.template_label)
        
        # 编辑模板按钮
        self.edit_template_btn = QPushButton("编辑模板")
        self.edit_template_btn.clicked.connect(self.edit_template)
        template_layout.addWidget(self.edit_template_btn)
        
        naming_layout.addLayout(template_layout)
        naming_group.setLayout(naming_layout)
        layout.addWidget(naming_group)

        file_group.setLayout(file_layout)
        layout.addWidget(file_group)

        # 处理按钮组
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)  # 减小按钮间距
        self.start_btn = QPushButton("开始处理")
        self.start_btn.setStyleSheet("QPushButton { padding: 8px; }")
        self.start_btn.clicked.connect(self.start_processing)
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setStyleSheet("QPushButton { padding: 8px; background-color: #f44336; color: white; }")
        self.cancel_btn.clicked.connect(self.cancel_processing)
        self.cancel_btn.setEnabled(False)
        buttons_layout.addWidget(self.start_btn)
        buttons_layout.addWidget(self.cancel_btn)
        layout.addLayout(buttons_layout)

        # 进度显示组
        progress_group = QGroupBox("处理进度")
        progress_layout = QVBoxLayout()

        # 整体进度
        self.overall_progress_label = QLabel("总进度:")
        self.overall_progress_bar = QProgressBar()
        progress_layout.addWidget(self.overall_progress_label)
        progress_layout.addWidget(self.overall_progress_bar)

        # 当前文件进度
        self.current_file_label = QLabel("当前处理:")
        self.current_progress_bar = QProgressBar()
        progress_layout.addWidget(self.current_file_label)
        progress_layout.addWidget(self.current_progress_bar)

        # 处理状态
        self.status_label = QLabel("就绪")
        progress_layout.addWidget(self.status_label)

        progress_group.setLayout(progress_layout)
        layout.addWidget(progress_group)

        # 日志组
        log_group = QGroupBox("操作日志")
        log_layout = QVBoxLayout()
        
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setLineWrapMode(QTextEdit.WidgetWidth)
        self.log_text.setStyleSheet("background-color: #f8f8f8; font-family: Consolas, 'Microsoft YaHei Mono';")
        self.log_text.setMinimumHeight(150)
        log_layout.addWidget(self.log_text)
        
        log_group.setLayout(log_layout)
        layout.addWidget(log_group)

        self.setLayout(layout)

        # 初始化视频路径列表
        self.video_paths = []
        self.add_log("批量场景关键帧提取功能已准备就绪...")

    def add_log(self, message):
        """添加日志到日志区域"""
        current_time = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        log_entry = f"[{current_time}] {message}"
        self.log_text.append(log_entry)
        # 滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def add_videos(self):
        """添加视频到列表"""
        files, _ = QFileDialog.getOpenFileNames(
            self, "选择视频文件", "", "视频文件 (*.mp4 *.avi *.mkv)"
        )
        
        if files:
            added_count = 0
            for file_path in files:
                if file_path not in self.video_paths:
                    self.video_paths.append(file_path)
                    self.video_list.addItem(os.path.basename(file_path))
                    added_count += 1
            
            if added_count > 0:
                self.status_label.setText(f"已添加 {added_count} 个视频文件")
                self.add_log(f"已添加 {added_count} 个视频文件")
                logging.info(f"Added {added_count} videos to batch scene extraction list")

    def remove_selected_video(self):
        """移除选中的视频"""
        selected_items = self.video_list.selectedItems()
        for item in selected_items:
            row = self.video_list.row(item)
            self.video_list.takeItem(row)
            del self.video_paths[row]
        
        self.status_label.setText(f"已移除 {len(selected_items)} 个视频")
        self.add_log(f"已移除 {len(selected_items)} 个视频")

    def clear_videos(self):
        """清空视频列表"""
        self.video_list.clear()
        self.video_paths.clear()
        self.status_label.setText("已清空视频列表")
        self.add_log("已清空视频列表")

    def select_output_dir(self):
        """选择输出目录"""
        dir_path = QFileDialog.getExistingDirectory(self, "选择输出目录")
        if dir_path:
            self.output_dir = dir_path
            self.output_label.setText(dir_path)
            self.add_log(f"设置输出目录: {dir_path}")
            logging.info(f"Selected output directory for batch scene extraction: {dir_path}")

    def start_processing(self):
        """开始批量处理"""
        if not self.video_paths:
            QMessageBox.warning(self, "警告", "请先添加要处理的视频文件")
            return
            
        # 检查批量处理至少需要两个视频文件
        if len(self.video_paths) < 2:
            QMessageBox.warning(self, "警告", "批量处理功能需要至少两个视频文件\n若只有一个视频，请使用单个文件处理功能")
            self.add_log("错误: 批量处理至少需要两个视频文件")
            return
            
        if not hasattr(self, 'output_dir'):
            QMessageBox.warning(self, "警告", "请先选择输出目录")
            return
            
        # 禁用相关控件
        self.set_controls_enabled(False)
        
        # 重置进度条
        self.overall_progress_bar.setValue(0)
        self.current_progress_bar.setValue(0)
        self.status_label.setText("正在初始化...")
        self.add_log("开始批量处理...")
        
        # 获取参数
        scene_threshold = self.threshold_slider.value()
        min_scene_length = self.minlen_spin.value()
        
        # 获取文件命名模板设置
        use_custom_template = self.get_use_custom_template()
        filename_template = self.get_filename_template()
        
        if use_custom_template:
            self.add_log(f"使用自定义命名模板: {filename_template}")
        
        self.add_log(f"场景检测阈值: {scene_threshold}, 最小场景长度: {min_scene_length}")
        self.add_log(f"共 {len(self.video_paths)} 个视频文件待处理")
        
        # 创建并启动处理线程
        self.processor = BatchSceneProcessor(
            self.video_paths,
            self.output_dir,
            scene_threshold,
            min_scene_length,
            use_custom_template,
            filename_template
        )
        
        # 连接信号
        self.processor.overall_progress.connect(self.update_overall_progress)
        self.processor.current_file_progress.connect(self.update_file_progress)
        self.processor.file_started.connect(self.on_file_started)
        self.processor.file_finished.connect(self.on_file_finished)
        self.processor.file_error.connect(self.on_file_error)
        self.processor.batch_finished.connect(self.on_batch_finished)
        self.processor.error.connect(self.on_error)
        
        # 启动线程
        self.processor.start()

    def cancel_processing(self):
        """取消处理"""
        if hasattr(self, 'processor') and self.processor.isRunning():
            self.processor.stop()
            self.status_label.setText("正在取消...")
            self.add_log("用户取消处理...")
            self.cancel_btn.setEnabled(False)

    def update_overall_progress(self, progress):
        """更新总体进度"""
        self.overall_progress_bar.setValue(progress)
        if progress % 10 == 0:
            self.add_log(f"总进度: {progress}%")

    def update_file_progress(self, progress, filename, current_frame, total_frames):
        """更新当前文件进度"""
        self.current_progress_bar.setValue(progress)
        self.status_label.setText(f"处理 {filename}: {current_frame}/{total_frames} 帧")
        if progress % 25 == 0:
            self.add_log(f"处理 {filename}: {progress}% ({current_frame}/{total_frames})")

    def on_file_started(self, filename):
        """开始处理文件"""
        self.current_file_label.setText(f"正在处理: {filename}")
        self.current_progress_bar.setValue(0)
        self.status_label.setText(f"开始处理 {filename}...")
        self.add_log(f"开始处理: {filename}")

    def on_file_finished(self, filename, output_dir):
        """文件处理完成"""
        self.status_label.setText(f"完成: {filename} -> {output_dir}")
        self.add_log(f"完成: {filename}")
        self.add_log(f"输出目录: {output_dir}")
        
        # 更新列表项样式或标记为已完成
        for i in range(self.video_list.count()):
            if self.video_list.item(i).text() == filename:
                self.video_list.item(i).setText(f"✓ {filename}")
                break

    def on_file_error(self, filename, error_message):
        """文件处理错误"""
        self.status_label.setText(f"错误: {filename} - {error_message}")
        self.add_log(f"错误: {filename} - {error_message}")
        
        # 更新列表项样式或标记为错误
        for i in range(self.video_list.count()):
            if self.video_list.item(i).text() == filename:
                self.video_list.item(i).setText(f"✗ {filename}")
                break

    def on_batch_finished(self):
        """批量处理完成"""
        self.set_controls_enabled(True)
        self.status_label.setText("批量处理完成")
        self.add_log("批量处理完成")
        
        QMessageBox.information(
            self,
            "完成",
            f"批量关键帧提取完成！\n输出目录：{self.output_dir}"
        )

    def on_error(self, error_message):
        """处理一般错误"""
        QMessageBox.critical(self, "错误", f"处理过程中出现错误：{error_message}")
        self.add_log(f"处理错误: {error_message}")
        self.set_controls_enabled(True)

    def set_controls_enabled(self, enabled):
        """启用或禁用控件"""
        self.start_btn.setEnabled(enabled)
        self.add_videos_button.setEnabled(enabled)
        self.remove_video_button.setEnabled(enabled)
        self.clear_videos_button.setEnabled(enabled)
        self.output_btn.setEnabled(enabled)
        self.threshold_slider.setEnabled(enabled)
        self.minlen_spin.setEnabled(enabled)
        self.cancel_btn.setEnabled(not enabled)

    def edit_template(self):
        """打开模板编辑对话框"""
        from ui.dialogs import FilenameTemplateDialog
        dialog = FilenameTemplateDialog(self.parent().settings, self)
        if dialog.exec_() == QDialog.Accepted:
            # 更新当前模板显示
            self.template_label.setText(self.parent().settings.get("filename_template"))
            self.use_custom_template_check.setChecked(self.parent().settings.get("use_custom_filename_template"))

    def get_use_custom_template(self):
        """获取是否使用自定义模板"""
        return self.use_custom_template_check.isChecked()
    
    def get_filename_template(self):
        """获取文件命名模板"""
        return self.parent().settings.get("filename_template") 