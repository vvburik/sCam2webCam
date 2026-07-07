import queue
import cv2
import ctypes
import winreg
import numpy as np

from PySide6.QtCore import Qt, QThread, Signal, Slot, QTimer
from PySide6.QtGui import QImage, QPixmap, QIcon
from PySide6.QtWidgets import (
    QMainWindow, QLabel, QVBoxLayout, QHBoxLayout, QWidget, 
    QPushButton, QDialog, QFormLayout, QLineEdit, QDialogButtonBox,
    QStatusBar, QSpinBox, QSizePolicy, QApplication, QComboBox, QSpacerItem,
    QGroupBox
)

from logger import log
import config
from i18n import t, load_language

def apply_titlebar_theme(hwnd, theme):
    try:
        is_dark = 2 if theme == "dark" else 0
        value = ctypes.c_int(is_dark)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(int(hwnd), 20, ctypes.byref(value), ctypes.sizeof(value))
        ctypes.windll.dwmapi.DwmSetWindowAttribute(int(hwnd), 19, ctypes.byref(value), ctypes.sizeof(value))
        bg_color = 0x00171111 if theme == "dark" else 0x00f6f4f3
        color = ctypes.c_int(bg_color)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(int(hwnd), 35, ctypes.byref(color), ctypes.sizeof(color))
    except Exception:
        pass

def get_installed_virtual_cameras():
    cameras = set()
    path = r"CLSID\{860BB310-5D01-11d0-BD3B-00A0C911CE86}\Instance"
    try:
        with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, path) as key:
            info = winreg.QueryInfoKey(key)
            for i in range(info[0]):
                try:
                    sub_key_name = winreg.EnumKey(key, i)
                    with winreg.OpenKey(key, sub_key_name) as sub_key:
                        friendly_name, _ = winreg.QueryValueEx(sub_key, "FriendlyName")
                        if friendly_name in ["OBS Virtual Camera", "Unity Video Capture"]:
                            cameras.add(friendly_name)
                except OSError:
                    continue
    except OSError:
        pass
    if not cameras:
        cameras.add("OBS Virtual Camera")
    return sorted(list(cameras))

class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        apply_titlebar_theme(self.winId(), config.settings.get('theme', 'dark'))
        self.setWindowTitle(t("settings_title"))
        self.setMinimumWidth(350)
        
        main_layout = QVBoxLayout(self)
        
        # IP Camera Group
        cam_group = QGroupBox(t("group_camera"))
        cam_layout = QFormLayout(cam_group)
        self.ip_input = QLineEdit(config.settings['ip_address'])
        cam_layout.addRow(t("ip_address"), self.ip_input)
        self.user_input = QLineEdit(config.settings['username'])
        cam_layout.addRow(t("login"), self.user_input)
        self.pass_input = QLineEdit(config.settings['password'])
        self.pass_input.setEchoMode(QLineEdit.Password)
        cam_layout.addRow(t("password"), self.pass_input)
        self.channel_input = QSpinBox()
        self.channel_input.setValue(config.settings['channel'])
        cam_layout.addRow(t("channel"), self.channel_input)
        main_layout.addWidget(cam_group)
        
        # App Group
        app_group = QGroupBox(t("group_app"))
        app_layout = QFormLayout(app_group)
        self.device_input = QComboBox()
        self.device_input.addItems(get_installed_virtual_cameras())
        self.device_input.setCurrentText(config.settings.get('virtual_device', 'OBS Virtual Camera'))
        app_layout.addRow(t("output_camera"), self.device_input)
        
        self.theme_input = QComboBox()
        self.theme_input.addItems(["dark", "light"])
        self.theme_input.setCurrentText(config.settings.get('theme', 'dark'))
        app_layout.addRow(t("theme"), self.theme_input)
        
        self.lang_input = QComboBox()
        self.lang_input.addItems(["en", "ru"])
        self.lang_input.setCurrentText(config.settings.get('language', 'en'))
        app_layout.addRow(t("language"), self.lang_input)
        main_layout.addWidget(app_group)
        
        self.buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        self.buttons.accepted.connect(self.accept)
        self.buttons.rejected.connect(self.reject)
        main_layout.addWidget(self.buttons)

    def accept(self):
        old_theme = config.settings.get('theme', 'dark')
        old_lang = config.settings.get('language', 'en')
        new_settings = self.get_settings()
        config.save_settings(new_settings)
        
        if old_lang != new_settings['language']:
            load_language(new_settings['language'])
            if self.parent():
                self.parent().retranslate_ui()
                
        if old_theme != new_settings['theme']:
            from style import get_style
            QApplication.instance().setStyleSheet(get_style(new_settings['theme']))
            if self.parent():
                apply_titlebar_theme(self.parent().winId(), new_settings['theme'])
        
        super().accept()

    def get_settings(self):
        return {
            "ip_address": self.ip_input.text(),
            "username": self.user_input.text(),
            "password": self.pass_input.text(),
            "channel": self.channel_input.value(),
            "theme": self.theme_input.currentText(),
            "virtual_device": self.device_input.currentText(),
            "language": self.lang_input.currentText()
        }

class PreviewWorker(QThread):
    frame_received = Signal(np.ndarray)

    def __init__(self, pipeline):
        super().__init__()
        self.queue = pipeline.subscribe(needs_copy=False)
        self.running = True

    def run(self):
        while self.running:
            try:
                frame = self.queue.get(timeout=1)
            except queue.Empty:
                continue
            if not self.running:
                break
            self.frame_received.emit(frame)

    def stop(self):
        self.running = False
        self.wait()

class MainWindow(QMainWindow):
    def __init__(self, pipeline, camera, virtual_camera):
        super().__init__()
        apply_titlebar_theme(self.winId(), config.settings.get('theme', 'dark'))
        self.pipeline = pipeline
        self.camera = camera
        self.virtual_camera = virtual_camera
        self.preview_enabled = True
        self.setWindowTitle(config.settings.get('preview_title', 'Scam2web'))
        transparent_pixmap = QPixmap(1, 1)
        transparent_pixmap.fill(Qt.transparent)
        self.setWindowIcon(QIcon(transparent_pixmap))
        self.resize(800, 600)
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        control_panel = QWidget()
        control_panel.setObjectName("control_panel")
        control_panel.setFixedWidth(260)
        control_layout = QVBoxLayout(control_panel)
        control_layout.setContentsMargins(20, 20, 20, 20)
        control_layout.setSpacing(14)
        control_layout.setAlignment(Qt.AlignTop)
        
        
        
        self.btn_virtual = QPushButton(t("btn_off_virtual") if self.virtual_camera.running else t("btn_on_virtual"))
        self.btn_virtual.setObjectName("btn_primary")
        self.btn_virtual.clicked.connect(self.toggle_virtual_camera)
        control_layout.addWidget(self.btn_virtual)
        
        self.btn_preview = QPushButton(t("btn_off_preview") if self.preview_enabled else t("btn_on_preview"))
        self.btn_preview.clicked.connect(self.toggle_preview)
        control_layout.addWidget(self.btn_preview)
        
        self.btn_reconnect = QPushButton(t("btn_reconnect"))
        self.btn_reconnect.clicked.connect(self.reconnect_camera)
        control_layout.addWidget(self.btn_reconnect)
        
        self.btn_settings = QPushButton(t("btn_settings"))
        self.btn_settings.clicked.connect(self.open_settings)
        control_layout.addWidget(self.btn_settings)
        
        control_layout.addStretch()
        
        main_layout.addWidget(control_panel)
        
        self.video_label = QLabel()
        self.video_label.setObjectName("video_label")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Ignored)
        self.video_label.setMinimumSize(400, 300)
        main_layout.addWidget(self.video_label, stretch=1)
        
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self.update_status)
        self.status_timer.start(1000)
        
        self.worker = PreviewWorker(self.pipeline)
        self.worker.frame_received.connect(self.update_image)
        self.worker.start()

    def toggle_virtual_camera(self):
        if self.virtual_camera.running:
            self.virtual_camera.stop()
            self.btn_virtual.setText(t("btn_on_virtual"))
        else:
            success = self.virtual_camera.start()
            if success:
                self.btn_virtual.setText(t("btn_off_virtual"))
            else:
                self.btn_virtual.setText(t("driver_not_found"))
                self.status_bar.setStyleSheet("color: red;")
                self.status_bar.showMessage(t("err_driver_not_found"), 5000)
                QTimer.singleShot(5000, lambda: self.status_bar.setStyleSheet(""))

    def toggle_preview(self):
        self.preview_enabled = not self.preview_enabled
        if self.preview_enabled:
            self.btn_preview.setText(t("btn_off_preview"))
            self.setMinimumSize(400, 300)
            self.setMaximumSize(16777215, 16777215)
            self.video_label.setVisible(True)
            self.resize(800, 600)
        else:
            self.btn_preview.setText(t("btn_on_preview"))
            self.video_label.setVisible(False)
            QApplication.processEvents()
            self.setFixedSize(self.minimumSizeHint())

    def reconnect_camera(self):
        self.status_bar.showMessage(t("status_reconnect"))
        self.camera.stop()
        self.camera.start()

    def open_settings(self):
        old_device = config.settings.get('virtual_device', 'OBS Virtual Camera')
        dlg = SettingsDialog(self)
        if dlg.exec():
            new_settings = dlg.get_settings()
            config.save_settings(new_settings)
            self.reconnect_camera()
            
            if old_device != new_settings.get('virtual_device'):
                if self.virtual_camera.running:
                    self.toggle_virtual_camera() # turns off
                self.toggle_virtual_camera() # turns back on with new device

    def update_status(self):
        if self.camera.is_connected:
            self.status_bar.showMessage(f"{t('status_connected')}: {self.camera.width}x{self.camera.height} | {self.camera.fps:.1f} FPS")
        else:
            self.status_bar.showMessage(t("status_connecting"))

    def retranslate_ui(self):
        self.btn_virtual.setText(t("btn_off_virtual") if self.virtual_camera.running else t("btn_on_virtual"))
        self.btn_preview.setText(t("btn_off_preview") if self.preview_enabled else t("btn_on_preview"))
        self.btn_reconnect.setText(t("btn_reconnect"))
        self.btn_settings.setText(t("btn_settings"))
        self.update_status()

    @Slot(np.ndarray)
    def update_image(self, frame):
        if not self.preview_enabled:
            return
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        h, w, ch = frame_rgb.shape
        bytes_per_line = ch * w
        qimg = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(
            self.video_label.size(),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.video_label.setPixmap(pixmap)

    def closeEvent(self, event):
        self.worker.stop()
        event.accept()
