from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import Qt, QRect
from PyQt6.QtGui import QPainter, QPen, QColor


class RegionSelector(QWidget):
    def __init__(self, on_capture_callback):
        super().__init__()

        self.start = None
        self.end = None
        self.on_capture_callback = on_capture_callback

        # Window setup
        self.setWindowOpacity(0.25)
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint
        )
        self.setWindowState(Qt.WindowState.WindowFullScreen)
        self.setCursor(Qt.CursorShape.CrossCursor)

        self.show()

    def mousePressEvent(self, event):
        self.start = event.pos()
        self.end = self.start
        self.update()

    def mouseMoveEvent(self, event):
        self.end = event.pos()
        self.update()

    def mouseReleaseEvent(self, event):
        self.end = event.pos()
        self.close()

        rect = QRect(self.start, self.end).normalized()

        x, y = rect.x(), rect.y()
        w, h = rect.width(), rect.height()

        # Prevent accidental tiny selections
        if w > 20 and h > 20:
            self.on_capture_callback(x, y, w, h)
        else:
            print("[WARNING] Selection too small")

    def paintEvent(self, event):
        if not self.start or not self.end:
            return

        painter = QPainter(self)

        # Selection border
        painter.setPen(QPen(Qt.GlobalColor.red, 3))

        # Light transparent fill
        painter.setBrush(QColor(255, 255, 255, 80))

        rect = QRect(self.start, self.end).normalized()
        painter.drawRect(rect)