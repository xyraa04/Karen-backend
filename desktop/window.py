
from PySide6.QtCore import Qt, Signal, Slot
from PySide6.QtGui import (
    QColor,
    QPainter,
    QLinearGradient,
    QBrush,
    QCloseEvent,
)
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel

from desktop.orb import KarenOrb


class KarenWindow(QWidget):

    state_changed = Signal(str)
    shutdown_requested = Signal()

    STATE_LABELS = {
        "sleeping": "●  SYSTEM STANDBY",
        "listening": "●  LISTENING",
        "thinking": "●  PROCESSING",
        "speaking": "●  SPEAKING",
    }

    def __init__(self):
        super().__init__()

        self.setWindowTitle("KAREN")
        self.setFixedSize(460, 560)

        self.allow_close = False
        self.drag_position = None

        self.setWindowFlags(
            Qt.WindowType.Window
            | Qt.WindowType.FramelessWindowHint
        )

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.setMouseTracking(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 28)
        layout.setSpacing(8)

        title = QLabel("KAREN")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            color: #E9EDFF;
            font-size: 23px;
            font-weight: 600;
            letter-spacing: 8px;
            background: transparent;
        """)

        subtitle = QLabel("PERSONAL INTELLIGENCE")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("""
            color: #7886B5;
            font-size: 9px;
            letter-spacing: 3px;
            background: transparent;
        """)

        self.orb = KarenOrb()
        self.orb.setFixedSize(340, 340)

        self.status = QLabel()
        self.status.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status.setStyleSheet("""
            color: #91A5FF;
            font-size: 10px;
            letter-spacing: 3px;
            background: transparent;
        """)

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch(1)

        layout.addWidget(
            self.orb,
            alignment=Qt.AlignmentFlag.AlignCenter
        )

        layout.addStretch(1)
        layout.addWidget(self.status)

        self.state_changed.connect(self.update_state)
        self.update_state("sleeping")

    @Slot(str)
    def update_state(self, state: str):
        if state not in self.STATE_LABELS:
            return

        self.status.setText(self.STATE_LABELS[state])
        self.orb.set_state(state)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        gradient = QLinearGradient(
            0, 0, self.width(), self.height()
        )

        gradient.setColorAt(0, QColor("#10182E"))
        gradient.setColorAt(0.5, QColor("#090D1B"))
        gradient.setColorAt(1, QColor("#15102B"))

        painter.setBrush(QBrush(gradient))
        painter.setPen(Qt.PenStyle.NoPen)

        painter.drawRoundedRect(
            self.rect().adjusted(1, 1, -1, -1),
            28,
            28
        )

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_position = (
                event.globalPosition().toPoint()
                - self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if self.drag_position is not None:
            self.move(
                event.globalPosition().toPoint()
                - self.drag_position
            )

    def mouseReleaseEvent(self, event):
        self.drag_position = None

    def closeEvent(self, event: QCloseEvent):
        if self.allow_close:
            event.accept()
            return

        event.ignore()
        self.shutdown_requested.emit()
