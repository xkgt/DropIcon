import sys

import pymunk
from PyQt5.QtGui import QPaintEvent, QIcon
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QPoint

space = pymunk.Space()
space.gravity = (0, 100)
size = (700, 700)


def add_walls(space, size):
    width, height = size
    # 定义墙体的厚度
    wall_thickness = 10

    # 创建四个边界墙，将墙体放在可视区域外
    walls = [
        # 底部墙，向下移动半个厚度
        pymunk.Segment(space.static_body, (0, -wall_thickness/2), (width, -wall_thickness/2), wall_thickness),
        # 顶部墙，向上移动半个厚度
        pymunk.Segment(space.static_body, (0, height+wall_thickness/2), (width, height+wall_thickness/2), wall_thickness),
        # 左侧墙，向左移动半个厚度
        pymunk.Segment(space.static_body, (-wall_thickness/2, 0), (-wall_thickness/2, height), wall_thickness),
        # 右侧墙，向右移动半个厚度
        pymunk.Segment(space.static_body, (width+wall_thickness/2, 0), (width+wall_thickness/2, height), wall_thickness)
    ]

    # 设置墙体的摩擦力和弹性
    for wall in walls:
        wall.friction = 0.5
        wall.elasticity = 0.5
        space.add(wall)


# 调用函数添加墙体
add_walls(space, size)


def on_drop(files, point: QPoint):
    for file_path in files:
        from PyQt5.QtGui import QPixmap
        pixmap = QPixmap(file_path)
        if pixmap.isNull():
            print(f"无法加载图片: {file_path}")
            continue
        
        # 限制图标最大尺寸为80x80
        width = pixmap.width()
        height = pixmap.height()
        if width > 150 or height > 150:
            pixmap = pixmap.scaled(150, 150, aspectRatioMode=1)  # Qt.KeepAspectRatio
            width = pixmap.width()
            height = pixmap.height()
        
        # 创建具有质量的动态刚体
        mass = 1.0  # 设置一个默认质量
        moment = pymunk.moment_for_box(mass, (width, height))
        body = pymunk.Body(mass, moment, pymunk.Body.DYNAMIC)
        
        shape = pymunk.Poly.create_box(body, (width, height))
        shape.friction = 0.5
        shape.elasticity = 0.5
        body.pixmap = pixmap
        body.position = (point.x(), point.y())
        space.add(body, shape)


def on_paint(event: QPaintEvent):
    from PyQt5.QtGui import QPainter
    painter = QPainter()
    painter.begin(window)
    for body in space.bodies:
        if hasattr(body, 'pixmap'):
            pixmap = body.pixmap
            # 获取物体的位置和角度
            x, y = body.position
            angle = body.angle  # 获取物体的角度（弧度）
            # 计算绘制图片时的左上角坐标（因为图片的锚点在中心）
            width = pixmap.width()
            height = pixmap.height()
            # 注意：PyQt的坐标系统与Pymunk不同，需要进行转换
            # 保存当前的变换状态
            painter.save()
            # 平移到物体中心位置
            painter.translate(int(x), int(y))
            # 根据物体角度进行旋转（注意：PyQt的角度是顺时针为正，而Pymunk是逆时针为正）
            painter.rotate(angle * 180 / 3.141592653589793)  # 弧度转角度，并取反
            # 绘制图片（以图片中心为锚点）
            painter.drawPixmap(int(-width/2), int(-height/2), pixmap)
            # 恢复之前的变换状态
            painter.restore()
    painter.end()


def on_update():
    # 每帧更新物理空间，60帧每秒意味着每次更新时间为1/60秒
    space.step(1/60.0)
    window.update()


def get_icon_path():
    import sys
    static_dir = sys._MEIPASS if hasattr(sys, 'frozen') else "."
    return static_dir + "/slm.ico"


if __name__ == '__main__':
    from dropicon.window import DropWindow

    app = QApplication(sys.argv)
    window = DropWindow(drop_callback=on_drop, paint_callback=on_paint)
    window.setWindowIcon(QIcon(get_icon_path()))
    # 添加定时器以定期调用on_update函数
    from PyQt5.QtCore import QTimer, QPoint

    timer = QTimer()
    timer.timeout.connect(on_update)
    timer.start(1000 // 60)  # 约60 FPS
    window.show()
    sys.exit(app.exec_())
