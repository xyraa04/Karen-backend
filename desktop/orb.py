
import math

from PySide6.QtCore import Qt, QTimer, QPointF
from PySide6.QtGui import (
    QColor,
    QPainter,
    QPainterPath,
    QRadialGradient,
)
from PySide6.QtWidgets import QWidget


class KarenOrb(QWidget):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setAttribute(
            Qt.WidgetAttribute.WA_TranslucentBackground
        )

        self.phase = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(16)
        
    def set_state(self, state: str):
        self.state = state
        self.update()

    def animate(self):
        self.phase += 0.025

        if self.phase >= math.tau:
            self.phase = 0.0

        self.update()

    def create_blob(self, cx, cy, radius, phase):
        path = QPainterPath()

        points = []
        segments = 180

        for i in range(segments):
            angle = math.tau * i / segments

            wave1 = math.sin(3 * angle + phase) * 0.045
            wave2 = math.sin(5 * angle - phase * 1.3) * 0.025
            wave3 = math.cos(2 * angle + phase * 0.7) * 0.025

            variation = 1 + wave1 + wave2 + wave3

            r = radius * variation

            x = cx + math.cos(angle) * r
            y = cy + math.sin(angle) * r

            points.append(QPointF(x, y))

        path.moveTo(points[0])

        for point in points[1:]:
            path.lineTo(point)

        path.closeSubpath()

        return path

    def paintEvent(self, event):
        painter = QPainter(self)

        painter.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        cx = self.width() / 2
        cy = self.height() / 2

        breath = math.sin(self.phase * 1.5) * 5
        radius = min(self.width(), self.height()) * 0.34 + breath

        blob = self.create_blob(
            cx,
            cy,
            radius,
            self.phase
        )

        painter.setPen(Qt.PenStyle.NoPen)

        # Outer atmospheric glow.
        for scale, alpha in [
            (1.65, 12),
            (1.45, 18),
            (1.25, 25),
        ]:
            glow_path = self.create_blob(
                cx,
                cy,
                radius * scale,
                self.phase
            )

            glow = QRadialGradient(
                cx,
                cy,
                radius * scale
            )

            glow.setColorAt(
                0.0,
                QColor(80, 100, 255, alpha)
            )

            glow.setColorAt(
                0.7,
                QColor(130, 45, 255, alpha // 2)
            )

            glow.setColorAt(
                1.0,
                QColor(0, 0, 0, 0)
            )

            painter.setBrush(glow)
            painter.drawPath(glow_path)

        # Main liquid body.
        body = QRadialGradient(
            cx - radius * 0.35,
            cy - radius * 0.4,
            radius * 1.8
        )

        body.setColorAt(0.0, QColor("#B8F5FF"))
        body.setColorAt(0.2, QColor("#48CFFF"))
        body.setColorAt(0.48, QColor("#426CFF"))
        body.setColorAt(0.75, QColor("#743BDE"))
        body.setColorAt(1.0, QColor("#17134F"))

        painter.setBrush(body)
        painter.drawPath(blob)

        # Moving cyan light inside the orb.
        highlight_x = (
            cx + math.sin(self.phase) * radius * 0.3
        )

        highlight_y = (
            cy + math.cos(self.phase * 0.8) * radius * 0.25
        )

        highlight = QRadialGradient(
            highlight_x,
            highlight_y,
            radius * 0.85
        )

        highlight.setColorAt(
            0.0,
            QColor(160, 245, 255, 110)
        )

        highlight.setColorAt(
            0.4,
            QColor(80, 170, 255, 45)
        )

        highlight.setColorAt(
            1.0,
            QColor(50, 100, 255, 0)
        )

        painter.setBrush(highlight)
        painter.drawPath(blob)

        # Soft reflective highlight.
        shine = QRadialGradient(
            cx - radius * 0.35,
            cy - radius * 0.45,
            radius * 0.55
        )

        shine.setColorAt(
            0.0,
            QColor(230, 255, 255, 100)
        )

        shine.setColorAt(
            0.35,
            QColor(170, 235, 255, 35)
        )

        shine.setColorAt(
            1.0,
            QColor(255, 255, 255, 0)
        )

        painter.setBrush(shine)
        painter.drawPath(blob)

        painter.end()
