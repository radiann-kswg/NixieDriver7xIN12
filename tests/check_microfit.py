"""Mk01 r2 の部品面での端子割当、ペグ位置と加工寸法を照合する。"""
from pathlib import Path
import sys, csv
from check_nets import child as one, children as many, sx

def verify(folder):
    root = sx.loads((folder / 'ND712Mk01.kicad_pcb').read_text(encoding='utf8'))
    fps = {one(f, 'property')[2]: f for f in many(root, 'footprint')}
    fid = 'Connector_Molex:Molex_Micro-Fit_3.0_43045-1212_2x06_P3.00mm_Vertical'
    for j in range(1, 8):
        f = fps['J'+str(j)]
        assert f[1] == fid and one(f, 'layer')[1] == 'F.Cu', f[1]
        assert one(f,'at')[1:] == [133, 91 + 12*(j-1), 180]
        props = {a[1]:a[2] for a in many(f,'property')}
        assert [props[k] for k in ('Manufacturer','MPN','LCSC','Assembly')] == ['Molex','43045-1212','C485572','Hand']
        pads = many(f,'pad')
        assert len(pads) == 14 and all(one(p,'drill')[1:] == [1.02] for p in pads)
        assert sorted([one(p,'at')[1:3] for p in pads if not p[1] and str(p[2])=='np_thru_hole']) == [[-3,3.94],[18,3.94]]
        for i,net in enumerate(['T1','T2','T3','T4','T5','T6','T7','T8','T9','T0','HV_A'+str(j),'HV_DP']):
            p, = [p for p in pads if p[1]==str(i+1)]
            assert one(p,'size')[1:] == [1.5,1.5]
            assert str(p[2]) == 'thru_hole' and one(p,'at')[1:3] == [3*(i%6),3*(i//6)]
            assert one(p,'net')[-1] == '/DRIVE/'+net
    def rows(fn):
        with (folder/fn).open(encoding='utf-8-sig',newline='') as f:
            return list(csv.reader(f))[1:]
    r, = [r for r in rows('BOM.csv') if r[2]=='43045-1212']
    assert set(r[0].split(',')) == {'J'+str(j) for j in range(1,8)} and r[3:8]==['Molex','C485572','Hand',fid,'7']
    assert {r[0]:int(r[2]) for r in rows('Harness-BOM.csv')} == {'43025-1200':7,'43030-0007':84}
    print('Micro-Fit 3.0  84 contacts / 14 peg holes / 7 headers / harness OK')

if __name__ == '__main__':
    verify(Path(sys.argv[1]))
