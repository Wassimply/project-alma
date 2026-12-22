"""Draw the ALMA mark in a PDF from the same paths the website uses."""
from pathlib import Path
import re
from reportlab.lib.colors import HexColor

BLUE = '#2E3AE8'


def mark(c, x, y, size):
    """The ALMA mark, from public/mark.svg."""
    c.saveState()
    c.translate(x, y + size)
    c.scale(size / 48, -size / 48)
    c.setFillColor(HexColor(BLUE))
    for d in re.findall(r' d="([^"]+)"', Path('public/mark.svg').read_text()):
        path, at, last = c.beginPath(), (0, 0), None
        for op, args in re.findall(r'([MHVCSZ])([^MHVCSZ]*)', d):
            v = [float(n) for n in re.findall(r'-?[\d.]+', args)]
            if op == 'M':
                at = v[0], v[1]; path.moveTo(*at)
            elif op == 'H':
                at = v[0], at[1]; path.lineTo(*at)
            elif op == 'V':
                at = at[0], v[0]; path.lineTo(*at)
            elif op in 'CS':
                step = 6 if op == 'C' else 4
                for i in range(0, len(v), step):
                    q = v[i:i + step]
                    first = q[:2] if op == 'C' else (2 * at[0] - last[0], 2 * at[1] - last[1])
                    path.curveTo(*first, *q[-4:]); last, at = q[-4:-2], tuple(q[-2:])
            else:
                path.close()
        c.drawPath(path, stroke=0, fill=1)
    c.restoreState()
