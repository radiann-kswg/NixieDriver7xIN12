"""r2 の J1〜J7 の形状と隣接関係を確認する。実測値や規格合否は出力しない。"""
from itertools import combinations, permutations
from math import dist, hypot, isclose, sqrt
from pathlib import Path
import csv
import sys
import sexpdata as sx


def many(t, key):
    return [a for a in t if isinstance(a, list) and str(a[0]) == key]


def one(t, key):
    item, = many(t, key)
    return item[1:]


def check(pcb):
    board = sx.loads(pcb.read_text(encoding='utf-8'))
    modules = {many(f, 'property')[0][2]: f for f in many(board, 'footprint')}
    holes = []
    for ref in ('H1', 'H2', 'H3', 'H4'):
        f = modules[ref]
        pad, = many(f, 'pad')
        assert str(pad[2]) == 'np_thru_hole' and one(pad, 'at')[:2] == [0, 0]
        assert one(pad, 'drill') == [3.2]
        holes.append(one(f, 'at')[:2])
    assert sorted(holes) == [[65, 55], [65, 173], [137, 55], [137, 173]]
    edges = [(one(l, 'start'), one(l, 'end')) for l in many(board, 'gr_line')
             if one(l, 'layer') == ['Edge.Cuts']]
    assert ([142, 55], [142, 173]) in edges
    pairs = []
    right, mounting = [], []
    for j in range(1, 8):
        ref = 'J' + str(j)
        f = modules[ref]
        assert '43045-1212' in f[1] and one(f, 'layer') == ['F.Cu']
        x0, y0, rot = one(f, 'at')
        assert (x0, y0, rot) == (133, 91 + 12*(j-1), 180)
        pads = [p for p in many(f, 'pad') if p[1]]
        assert sorted(int(p[1]) for p in pads) == list(range(1, 13))
        xy, nets = {}, {}
        for p in pads:
            i = int(p[1])
            assert str(p[2]) == 'thru_hole' and one(p, 'drill') == [1.02]
            assert str(p[3]) == ('roundrect' if i == 1 else 'circle')
            assert one(p, 'size') == [1.5, 1.5] and one(p, 'at')[2] % 90 == 0
            u, v = one(p, 'at')[:2]
            assert (u, v) == (3*((i-1) % 6), 3*((i-1)//6))
            # この版は全コネクタが180°回転。部品面、KiCad絶対座標。
            x, y = xy[i] = (x0-u, y0-v)
            nets[i] = one(p, 'net')[-1].split('/')[-1]
            assert nets[i] == ('T'+str(i % 10) if i < 11 else 'HV_A'+str(j) if i == 11 else 'HV_DP')
            assert 55 <= y <= 173
            right.append(142-x-0.75)
            # 銅を外接正方形に拡大した時の穴縁との平面距離。ねじ頭等は含まない。
            mounting.extend(hypot(max(0, abs(x-a)-0.75), max(0, abs(y-b)-0.75))-1.6 for a,b in holes)
        links = {(a,b) for a,b in combinations(sorted(xy), 2) if isclose(dist(xy[a], xy[b]), 3)}
        actual = {p for p in links if 11 in p or 12 in p}
        assert len(links) == 16 and actual == {(5,11), (10,11), (11,12), (6,12)}
        for a, b in sorted(links):
            # 円と角丸四角の軸方向の投影。配線や周囲の面銅を含まない。
            gap = dist(xy[a], xy[b])-1.50
            pairs.append([ref, a, nets[a], *xy[a], b, nets[b], *xy[b], f'{gap:.2f}',
                          'A' if 11 in (a,b) else 'DP' if 12 in (a,b) else '数字間'])
    choices = [(sum(a in t for t in links), sum(a in t or dp in t for t in links))
               for a, dp in permutations(range(1, 13), 2)]
    assert len(choices) == 132 and min(choices) == (2, 3)
    assert len(pairs) == 112 and min(right) == 8.25 and min(mounting) > 8.20
    print(f'{len(pairs)} pairs, 28 include A or DP, 1.50 mm nominal. '
          f'Right edge {min(right):.2f} mm, M3 bound {min(mounting):.4f} mm.')
    return pairs


def energy():
    # 仮定した入力蓄積エネルギーだけを移すモデル。遮断器や昇圧器の保証値ではない。
    start = 196.090881
    for cap in (4.70, 3.76, 3.50, 2.00, 1.50):
        v = sqrt(start**2 + 264 * 13**2 / cap)
        current = (v-135-0.6)/(18.2*0.99)
        print(f'{cap:.2f} uF -> {v:.3f} V, {current:.3f} mA')
    for v in (135+0.6+5*18.2*0.99, 250):
        print(f'{v:.2f} V at {264 * 13**2 / (v**2-start**2):.4f} uF')


if __name__ == '__main__':
    if not __debug__:
        sys.exit('Run without -O')
    rows = check(Path(sys.argv[1]))
    energy()
    if len(sys.argv) > 2:
        with Path(sys.argv[2]).open('x', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['基板端子', '極1', 'ネット1', 'X1mm', 'Y1mm', '極2', 'ネット2',
                        'X2mm', 'Y2mm', '公称銅端間隔mm', '隣接区分'])
            w.writerows(rows)
