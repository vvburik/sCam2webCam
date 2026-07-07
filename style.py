STYLE_DARK = """
QWidget {
    background-color: #111117;
    color: #e0e0e0;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 14px;
}
#control_panel {
    background-color: #111117;
    border-right: none;
}
#title_label {
    font-size: 18px;
    font-weight: 700;
    color: #7aa2f7;
    padding-bottom: 20px;
    padding-top: 10px;
}
QPushButton {
    background-color: #292936;
    color: #ffffff;
    border: 1px solid #3b3b4d;
    border-radius: 8px;
    padding: 12px 16px;
    font-weight: 600;
    text-align: left;
}
QPushButton:hover {
    background-color: #3b3b4d;
    border: 1px solid #54546d;
}
QPushButton:pressed {
    background-color: #54546d;
}
QPushButton:disabled {
    background-color: #16161e;
    color: #555566;
    border: 1px solid #292936;
}
QPushButton#btn_primary {
    background-color: #7aa2f7;
    color: #0d0d12;
    border: none;
}
QPushButton#btn_primary:hover {
    background-color: #8db1ff;
}
QPushButton#btn_primary:pressed {
    background-color: #668ee0;
}
QLineEdit, QSpinBox {
    background-color: #16161e;
    border: 1px solid #3b3b4d;
    border-radius: 6px;
    padding: 10px;
    color: #ffffff;
}
QLineEdit:focus, QSpinBox:focus {
    border: 1px solid #7aa2f7;
}
QStatusBar {
    background-color: #111117;
    color: #a9b1d6;
    border-top: 1px solid #292936;
}
QDialog {
    background-color: #111117;
}
QLabel {
    background-color: transparent;
}
#video_label {
    background-color: #1a1a24;
    border-radius: 12px;
    margin: 15px;
}
QComboBox#lang_selector {
    background-color: transparent;
    border: none;
    color: #6b7280;
    font-weight: bold;
    padding: 4px 8px;
}
QComboBox#lang_selector:hover {
    color: #e0e0e0;
}
QComboBox#lang_selector::drop-down {
    border: none;
    width: 0px;
}
QComboBox#lang_selector QAbstractItemView {
    background-color: #1a1a24;
    border: 1px solid #2d2d3d;
    border-radius: 6px;
    selection-background-color: #3b82f6;
    outline: none;
}
"""

STYLE_LIGHT = """
QWidget {
    background-color: #f3f4f6;
    color: #1f2937;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 14px;
}
#control_panel {
    background-color: #f3f4f6;
    border-right: none;
}
#title_label {
    font-size: 18px;
    font-weight: 700;
    color: #3b82f6;
    padding-bottom: 20px;
    padding-top: 10px;
}
QPushButton {
    background-color: #e5e7eb;
    color: #1f2937;
    border: 1px solid #d1d5db;
    border-radius: 8px;
    padding: 12px 16px;
    font-weight: 600;
    text-align: left;
}
QPushButton:hover {
    background-color: #d1d5db;
    border: 1px solid #9ca3af;
}
QPushButton:pressed {
    background-color: #9ca3af;
}
QPushButton:disabled {
    background-color: #f3f4f6;
    color: #9ca3af;
    border: 1px solid #e5e7eb;
}
QPushButton#btn_primary {
    background-color: #3b82f6;
    color: #ffffff;
    border: none;
}
QPushButton#btn_primary:hover {
    background-color: #60a5fa;
}
QPushButton#btn_primary:pressed {
    background-color: #2563eb;
}
QLineEdit, QSpinBox, QComboBox {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    padding: 10px;
    color: #1f2937;
}
QGroupBox {
    border: 1px solid #d1d5db;
    border-radius: 8px;
    margin-top: 14px;
    padding-top: 16px;
    padding-bottom: 8px;
    color: #1f2937;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 4px;
    color: #3b82f6;
    font-weight: bold;
}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
    border: 1px solid #3b82f6;
}
QStatusBar {
    background-color: #f3f4f6;
    color: #4b5563;
    border-top: 1px solid #e5e7eb;
}
QDialog {
    background-color: #f3f4f6;
}
QLabel {
    background-color: transparent;
}
#video_label {
    background-color: #e5e7eb;
    border-radius: 12px;
    margin: 15px;
}
QComboBox#lang_selector {
    background-color: transparent;
    border: none;
    color: #9ca3af;
    font-weight: bold;
    padding: 4px 8px;
}
QComboBox#lang_selector:hover {
    color: #1f2937;
}
QComboBox#lang_selector::drop-down {
    border: none;
    width: 0px;
}
QComboBox#lang_selector QAbstractItemView {
    background-color: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 6px;
    selection-background-color: #3b82f6;
    outline: none;
}
"""

def get_style(theme):
    if theme == "light":
        return STYLE_LIGHT
    return STYLE_DARK
