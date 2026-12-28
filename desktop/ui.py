"""Các hàm dựng bố cục và màu sắc dùng chung cho cửa sổ PyQt5."""

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout,
                             QComboBox, QSizePolicy)
from .visuals import icon

DARK = ["#111524", "#1c2135", "#f3f5ff", "#b9c1d9", "#323951", "#272d45", "#342e5c", "#b5a7ff", "#5cdebc"]
LIGHT = ["#f6f7fc", "#ffffff", "#20233f", "#676e89", "#e2e5f1", "#f1f3fb", "#efedff", "#604ae1", "#118169"]


def style(dark):
    bg, card, fg, sub, edge, light, soft, accent, green = DARK if dark else LIGHT
    return f"""
    QWidget {{ background:transparent; color:{fg}; font-family:Inter; font-size:14px; border:0; }}
    QMainWindow, #canvas, QScrollArea, QScrollArea > QWidget > QWidget {{ background:{bg}; }}
    #sidebar {{background:{card}; border-right:1px solid {edge};}}
    #panel {{background:{card}; border:1px solid {edge}; border-radius:18px;}}
    #muted, #off {{color:{sub}; font-size:13px;}}
    #state {{color:{green}; font-size:12px;}}
    #section {{color:{sub}; font-size:11px; font-weight:bold; padding-left:11px;}}
    #heading {{font-size:26px; font-weight:bold;}}
    #subtitle {{font-size:19px; font-weight:bold;}}
    #title {{font-size:16px; font-weight:bold;}}
    #value {{font-size:23px; font-weight:bold;}}
    #hint {{background:{light}; color:{sub}; padding:12px; border-radius:12px;}}
    #tray {{background:{light}; border-radius:10px;}}
    #accent {{color:{accent}; font-weight:bold;}}
    QPushButton {{padding:6px 10px; border-radius:9px;}}
    QPushButton#nav {{text-align:left; padding:11px; color:{sub};}}
    QPushButton#nav:checked {{background:{soft}; color:{accent}; font-weight:bold;}}
    QPushButton#title {{text-align:left; padding:0;}}
    QPushButton#ghost, QComboBox {{border:1px solid {edge}; background:{card}; padding:7px 10px; border-radius:9px;}}
    QPushButton#round {{background:{card}; border:1px solid {edge}; border-radius:18px; padding:0;}}
    QPushButton#level {{font-size:13px; padding:5px 4px; color:{sub};}}
    QPushButton#primary, QPushButton#level:checked {{background:#7660ee; color:white; font-weight:bold;}}
    QPushButton:hover, QPushButton#ghost:hover, QPushButton#round:hover, QPushButton#level:hover {{background:{soft}; color:{accent};}}
    QPushButton:focus, QComboBox:focus {{border:1px solid {accent};}}
    QPushButton:disabled, QComboBox:disabled {{color:{sub};}}
    QComboBox {{font-size:13px;}}
    QComboBox#mode {{background:{soft}; color:{accent}; padding:5px; border:0; font-weight:bold;}}
    QComboBox::drop-down {{border:none; width:16px;}}
    QComboBox QAbstractItemView {{background:{card}; color:{fg}; selection-background-color:{soft}; selection-color:{fg};}}
    QToolTip {{background:{card}; color:{fg}; border:1px solid {edge}; padding:6px;}}
    QSlider::groove:horizontal {{height:6px; border-radius:3px; background:{edge};}}
    QSlider::sub-page:horizontal {{border-radius:3px; background:#8b7cf9;}}
    QSlider::handle:horizontal {{width:14px; margin:-6px 0; background:#8b7cf9; border:2px solid white; border-radius:9px;}}
    QSlider#lamp::sub-page:horizontal, QSlider#lamp::handle:horizontal {{background:#ffba46;}}
    QScrollBar:vertical {{width:8px; background:transparent;}}
    QScrollBar::handle:vertical {{background:{edge}; border-radius:4px; min-height:26px;}}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{height:0;}}
    """


def label(text="", role="", wrap=False):
    item = QLabel(text)
    item.setObjectName(role)
    item.setWordWrap(wrap)
    return item


def button(text, action, role="ghost", glyph=None, color="#9886fc"):
    item = QPushButton(text)
    item.setObjectName(role)
    item.setCursor(Qt.PointingHandCursor)
    item.clicked.connect(lambda checked: action())
    if glyph:
        item.setIcon(icon(glyph, color))
    return item


class Picker(QComboBox):
    def paintEvent(self, event):
        from PyQt5.QtGui import QPainter
        super().paintEvent(event)
        painter = QPainter(self)
        icon("down", "#9284db").paint(painter, self.width()-17, self.height()//2-6, 13, 13)


def combo(options, index, action):
    item = Picker()
    item.addItems(list(options))
    item.setCurrentIndex(index)
    item.activated[int].connect(action)
    item.setCursor(Qt.PointingHandCursor)
    return item


def box(role="panel", horizontal=False, pad=18, gap=10):
    frame = QFrame()
    frame.setObjectName(role)
    frame.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    layout = (QHBoxLayout if horizontal else QVBoxLayout)(frame)
    layout.setContentsMargins(pad, pad, pad, pad)
    layout.setSpacing(gap)
    return frame, layout


def row(layout, *items, gap=9):
    line = QHBoxLayout()
    line.setSpacing(gap)
    for item in items:
        if item is None:
            line.addStretch()
        else:
            line.addWidget(item)
    layout.addLayout(line)
    return line
