# art/reach.py <out.png>: aim_ring.png, for Q's reach and E's landing: the game's own aim circle (circle_reticle.dds), drawn again after its
# measures and colours [M: "mimic the games' style"]. The game's file itself is not ours to publish. Outer edge at 0.46 of the width, as ring_edge.png
import os, sys, math
os.environ['QT_QPA_PLATFORM'] = 'offscreen'
from PySide6.QtGui import QImage, QPainter, QColor, QPen, QRadialGradient, QGuiApplication, QBrush, QPainterPath
from PySide6.QtCore import QPointF, Qt
app = QGuiApplication([]); N = 1024; mid = QPointF(N / 2, N / 2); R = .46 * N
TEAL, PALE = QColor(60, 255, 238, 235), QColor(166, 230, 255, 185)
q = QImage(N, N, QImage.Format_ARGB32); q.fill(QColor(170, 246, 255, 0)); p = QPainter(q); p.setRenderHint(QPainter.Antialiasing)
g = QRadialGradient(mid, R)
# the game's file says 23 to 50, but drawn as an effect that is a thick mist (seen); this looks like its own
for at, a in ((0, 3), (.5, 5), (.9, 9), (1, 14)): g.setColorAt(at, QColor(170, 246, 255, a))
p.setPen(Qt.NoPen); p.setBrush(QBrush(g)); p.drawEllipse(mid, R, R); p.setBrush(Qt.NoBrush)
OUT, IN = R - 3, R * .937
for r, wide, c in ((OUT, 6, TEAL), (IN, 3.5, TEAL), (R * .904, 3, PALE)):
    p.setPen(QPen(c, wide)); p.drawEllipse(mid, r, r)
def spot(deg, v):   # v: 0 = the outer line, 1 = the inner one
    r, a = OUT + (IN - OUT) * v, math.radians(deg); return QPointF(mid.x() + r * math.cos(a), mid.y() + r * math.sin(a))
def stroke(base, way, wide, pts):
    s = [spot(base + way * u, v) for u, v in pts]; path = QPainterPath(s[0])
    for i in range(1, len(s) - 1): path.quadTo(s[i], (s[i] + s[i + 1]) / 2 if i < len(s) - 2 else s[-1])
    if len(s) == 2: path.lineTo(s[1])
    p.setPen(QPen(TEAL, wide, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)); p.drawPath(path)
SWIRL = [(4.5, [(5.4, 0), (6.9, .45), (8.7, 1)]),                                                   # the big stem
  (4, [(4.6, .02), (2.4, .1), (2.0, .5), (3.4, 1)]),                                                # the arch down to the inner line
  (3.5, [(3.0, .85), (3.4, .3), (5.2, .4), (5.6, .8), (4.8, 1)]), (3, [(3.7, .72), (3.8, .5), (4.4, .52)]),   # the curl
  (3, [(6.9, .03), (8.2, .55), (9.4, .85), (11, .76)]), (2.5, [(8.4, .05), (9.0, .3), (10, .45)]),  # leaves outside
  (2.5, [(6.2, .7), (6.9, .97)]), (3.5, [(.2, .32), (1.0, .22), (1.9, .05)]), (2.5, [(1.2, .72), (2.1, .5)])]
THORNS = [(3.5, [(3.0, .05), (2.2, .4), (1.4, .82)]), (3, [(5.1, .05), (4.5, .3), (3.6, .5)])]
for k in range(8):
    for way in (1, -1):
        for wide, pts in SWIRL: stroke(22.5 + 45 * k, way, wide, pts)
        for wide, pts in THORNS: stroke(45 * k, way, wide, pts)
p.end(); q.save(sys.argv[1])
