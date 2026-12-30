# art/line.py <folder>: line_far.png and line_near.png, for how far Q can be thrown while it is held [M: "make the line whatever thinness the one in Beryl's
# kit was"]: the line of the ring around Beryl's pillars (tools/beryl/art/fxpics.py, ring_edge) at 7 m: 0.12 m wide with a faint glow, without her drawing
# inside. White: make.js gives it her blue. Two pictures, so it stays about as thin while it grows. Its middle at 0.46 * 0.985 of the width, as hers
import os, sys
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtGui import QImage, QPainter, QColor, QPen, QGuiApplication
from PySide6.QtCore import QPointF, Qt
app = QGuiApplication([]); N = 2048; mid = QPointF(N / 2, N / 2); R = .46 * N
for name, radius in (('far', 26.5), ('near', 10)):              # the radius in metres at which the line has that width
    one = R / radius                                            # pixels a metre
    q = QImage(N, N, QImage.Format_ARGB32); q.fill(QColor(255, 255, 255, 0)); p = QPainter(q); p.setRenderHint(QPainter.Antialiasing)
    for wide, a in ((.7, 14), (.45, 26), (.28, 50), (.12, 255)):
        p.setPen(QPen(QColor(255, 255, 255, a), wide * one)); r = R - .1 * one; p.drawEllipse(mid, r, r)
    p.end(); q = q.scaled(1024, 1024, Qt.IgnoreAspectRatio, Qt.SmoothTransformation); q.save(os.path.join(sys.argv[1], 'line_' + name + '.png'))
