import sys
from PySide6.QtGui import QImage, QPainter, QGuiApplication
app = QGuiApplication(sys.argv[:1]); out, w, h, cols, *names = sys.argv[1:]; w, h, cols = int(w), int(h), int(cols)
s = QImage(w * cols, h * ((len(names) + cols - 1) // cols), QImage.Format_RGB32); p = QPainter(s)
for i, n in enumerate(names):
    im = QImage('C:/Games/Branson-Test/out/mon/' + n + '.png'); a = im.width() * .6; b = a * h / w
    p.drawImage(i % cols * w, i // cols * h, im.copy(int(im.width() * .2), int(im.height() * .5 - b / 2), int(a), int(b)).scaled(w, h))
p.end(); s.save(out)
