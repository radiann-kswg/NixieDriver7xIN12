"""KiCad 10 の netlist (kicadsexpr) から Mk00 の信号順と Mk01 の保護・電源を検査。"""
import sys,sexpdata as sx
def children(x,k): return [a for a in x if isinstance(a,list) and str(a[0])==k]
def child(x,k): return children(x,k)[0]
def read(f):
    tree=sx.loads(open(f,encoding='utf8').read())
    nets={}
    for n in children(child(tree,'nets'),'net'):
        for p in children(n,'node'):
            key=child(p,'ref')[1],int(child(p,'pin')[1])
            assert key not in nets
            nets[key]=child(n,'name')[1]
    return nets
def at(r,p):return nets[r,p]
def check(drv,pwr,original=None):
    global nets
    # Mk00 の実ファイルに対する任意の回帰試験。旧電源端子の流用は不可。
    if original:
        old=read(original)
        for j,u in enumerate([3,6,7,4],1):
            assert old['J10',j]==old['U1',u]
        assert old['J10',5]==old['U6',1]
        for j,u in enumerate(['U2','U3','U4','U5','U7','U8','U9'],1):
            assert old['J9',j]==old[u,1]
            conn='J'+str(j)
            assert old[conn,11]==old[u,3]
            assert old[conn,12]==old['U6',4]
            for num,pin in enumerate([15,8,9,13,14,11,10,1,2,16],1):
                assert old[conn,num]==old['U1',pin]
        print('Mk00 84 socket positions, 7 scan and 5 BCD/DP positions OK')
    from pathlib import Path
    def values(file):
        tree=sx.loads(Path(file).read_text(encoding='utf8'))
        return {child(c,'ref')[1]:child(c,'value')[1] for c in children(child(tree,'components'),'comp')}
    vals=values(drv)
    assert all(vals['R'+str(i)]=='8k2' for i in range(1,11))
    assert vals['R11']=='10k' and vals['R12']=='180k'
    assert all(vals['R'+str(i)]=='220' for i in range(13,21))
    assert all(vals['R'+str(i)]=='10k' for i in range(21,33))
    assert all(vals['D'+str(i)]=='47V' for i in range(1,11))
    assert values(pwr)['R1']==values(pwr)['R2']=='220k'
    nets=read(drv)
    assert ('J11',1) in nets and ('J8',3) not in nets,'Separate HV input required'
    v,g=at('J8',1),at('J8',2)
    assert v==at('U1',5)==at('U11',14)==at('U10',10)
    assert g==at('U1',12)==at('U11',7)==at('U10',9)==at('J11',2)==at('J12',1)
    assert len({g,v,at('J11',1),at('R11',2)})==4 and at('R11',1)==at('J11',1)
    for j,(i,o,oe,u) in enumerate([(2,3,1,3),(5,6,4,6),(9,8,10,7),(12,11,13,4)],1):
        assert at('J10',j)==at('U11',i) and at('U11',o)==at('U1',u) and at('U11',oe)==g
    assert len({at('J10',j) for j in range(1,6)} | {at('J9',j) for j in range(1,8)})==12
    for i in range(12):
        r='R'+str(21+i)
        assert at(r,2)==g and at(r,1)==(at('J10',i+1) if i<4 else at('J9',i-3) if i<11 else at('J10',5))
    assert at('J12',2)==g
    for s in range(1,8):
        conn='J'+str(s)
        assert len({at(conn,k) for k in range(1,13)})==12
        for n,u in enumerate([16,15,8,9,13,14,11,10,1,2]):
            t=str(n or 10)
            assert at(conn,n or 10)==at('R'+t,2)!=at('U1',u)
            assert at('U1',u)==at('R'+t,1)==at('D'+t,1) and at('D'+t,2)==g
        assert at(conn,12)==at('R12',1)
    assert len({at('J'+str(k),11) for k in range(1,8)})==7
    for j,u in enumerate(['U2','U3','U4','U5','U7','U8','U9','U6'],1):
        assert at('U10',j)==(at('J9',j) if j<=7 else at('J10',5))
        assert at('U10',19-j)==at(u,2)
        assert at('R'+str(12+j),1)==v and at('R'+str(12+j),2)==at(u,1)
        if j<=7:
            assert at(u,4)==at('R11',2) and at(u,3)==at('J'+str(j),11)
        else:
            assert at(u,4)==at('R12',2) and at(u,3)==g
    print('7 x (10 cathodes + A + DP), BCD, ULN, optos and clamps OK')
    nets=read(pwr)
    assert at('J1',1)==at('F1',1) and at('F1',2)==at('FB1',1) and at('FB1',2)==at('D1',2)
    assert at('D1',1)==at('U1',1)==at('Q2',2)==at('Q1',2)==at('R11',1)==at('C1',1)==at('C2',1)
    assert at('U1',3)==at('C3',1)==at('C4',1)==at('J2',1)
    assert at('J3',3)==at('JP1',2) and at('J3',1)==at('R4',1)
    assert at('J4',1)==at('J5',1)==at('R1',1) and at('R1',2)==at('R2',1)
    assert len(set(nets.values()))==len({at(k,p) for k,p in [('J1',1),('J1',3),('R12',1),('FB1',2),('Q3',3),('F1',2),('D1',1),('U1',2),('U1',3),('J4',1),('R1',2),('JP1',1),('JP1',2),('J3',1),('U2',2),('U2',1),('Q2',1),('Q1',1),('R5',2)]})==19
    assert at('R5',1)==at('J4',1) and at('R5',2)==at('R6',1)
    assert at('R6',2)==at('R7',1)==at('R8',2)==at('U2',2)
    assert at('U2',1)==at('R10',2) and at('U2',3)==at('R7',2)==at('R9',2)==at('U1',2)
    assert at('R11',2)==at('R10',1)==at('Q1',1)
    assert at('Q2',1)==at('Q1',3)==at('R8',1)==at('R9',1)
    assert at('Q2',3)==at('R12',1) and at('R12',2)==at('JP1',1)
    assert [values(pwr)['R'+str(k)] for k in range(4,12)]==['10k','220k 0.5%','220k 0.5%','8k66 0.1%','15k','3k9','2k2','1k']
    assert all(at(k,2)==at('U1',2) for k in 'J1 J2 J3 J4 J5 C1 C2 C3 C4 R2 R3 R4'.split())
    assert at('J1',3).startswith('unconnected-') and list(nets.values()).count(at('J1',3))==1
    assert at('C5',1)==at('U2',2) and at('C5',2)==at('U2',3)
    assert at('Q3',1)==at('Q2',1) and at('Q3',2)==at('J3',1)
    assert at('Q3',3)==at('R13',2) and at('R13',1)==at('J3',3)
    v=values(pwr)
    assert [v[r] for r in ('J1','FB1','R12','C5','R13','Q3')]==['DC 12V','120R 100MHz','4R7 2W','1n C0G','10k','2N7002']
    print('Power path, J3 SD/G/VIN, TL431 latch and MOSFET, 5V and HV bleeder OK')
if __name__=='__main__':check(*sys.argv[1:])
