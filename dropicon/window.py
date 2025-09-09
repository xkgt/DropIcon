import sys

from PyQt5.QtGui import QDragEnterEvent, QDropEvent, QPaintEvent
from PyQt5.QtWidgets import QApplication, QMainWindow


class DropWindow(QMainWindow):
    def __init__(self, drop_callback=None, paint_callback=None):
        super().__init__()
        self.setWindowTitle("拖拽图标")
        self.setGeometry(100, 100, 700, 700)
        self.setAcceptDrops(True)
        self.drop_callback = drop_callback
        self.paint_callback = paint_callback

    def dragEnterEvent(self, event: QDragEnterEvent):
        """
        拖拽进入窗口事件
        """
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event: QDropEvent):
        """
        拖拽释放事件 - 拖拽回调函数
        """
        files = [u.toLocalFile() for u in event.mimeData().urls()]
        if self.drop_callback:
            # 修改: 传递文件列表和鼠标坐标
            self.drop_callback(files, event.pos())
        event.acceptProposedAction()

    def paintEvent(self, event: QPaintEvent):
        """
        窗口绘制回调函数
        """
        # 调用自定义绘制函数
        if self.paint_callback:
            self.paint_callback(event)
        # 调用父类的paintEvent以确保正常绘制
        super().paintEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DropWindow()
    window.show()
    sys.exit(app.exec_())