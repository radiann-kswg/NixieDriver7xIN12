"""Mk00 / Mk01 の J1 を部品面で比較する。引数は順番に電源 PCB ファイル2個。"""
from pathlib import Path
import json
import sys
from check_nets import child as c, children as C, sx

def field(x, key):
    return next(y[2] for y in C(x, 'property') if y[1] == key)

def measure(path):
    board = sx.loads(path.read_text(encoding='utf-8'))
    fp, = [f for f in C(board, 'footprint') if field(f, 'Reference') == 'J1']
    assert fp[1] == 'Connector_BarrelJack:BarrelJack_Kycon_KLDX-0202-xC_Horizontal'
    assert c(fp, 'layer')[1] == 'F.Cu'
    at = c(fp, 'at')
    x, y = at[1:3]
    angle = at[3] if len(at) > 3 else 0
    assert angle in (-90, 0)
    edges = [c(t, 'start')[1:3] for t in C(board, 'gr_line') if c(t, 'layer')[1] == 'Edge.Cuts']
    depth = y - min(p[1] for p in edges) if angle == -90 else x - min(p[0] for p in edges)
    rect, = [t for t in C(fp, 'fp_rect') if c(t, 'layer')[1] == 'F.Fab']
    assert c(rect, 'start')[1:] == [-13.9, -4.5] and c(rect, 'end')[1:] == [.6, 4.5]
    pads = []
    for pad in C(fp, 'pad'):
        assert str(pad[2]) == 'thru_hole'
        pos, drill = c(pad, 'at'), c(pad, 'drill')
        assert str(drill[1]) == 'oval'
        rot = ((pos[3] if len(pos) > 3 else 0) - angle) % 180
        assert rot in (0, 90)
        dims = drill[2:][::-1] if rot == 90 else drill[2:]
        pads.append([int(pad[1]), round(13.9 + pos[1], 6), pos[2], *dims])
    return dict(board=path.stem, angle=angle, recess_mm=round(depth-13.9, 6),
                pad1=[x, y], slots=sorted(pads))

def compare(mk00, mk01):
    data = [measure(mk00), measure(mk01)]
    assert data[0]['slots'] == data[1]['slots'] == [
        [1,13.9,0,1,3.5], [2,7.7,0,1,3], [3,10.7,4.7,3,1]]
    assert [r['angle'] for r in data] == [-90, 0]
    assert [r['recess_mm'] for r in data] == [2.8, 0.7]
    return data

if __name__ == '__main__':
    print(json.dumps(compare(*map(Path, sys.argv[1:])), indent=2))
