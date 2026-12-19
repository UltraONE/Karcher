"""Kärcher WV 50. Запуск python WV50.py с cadquery 2.8.0. Все размеры в мм.
Z от плоскости бурта, +X к кнопке. Модель строится без сетки и внешних файлов.
"""
from pathlib import Path
from math import sin, cos, pi, sqrt, comb
import cadquery as cq
from OCP.Geom import Geom_BezierSurface
from OCP.TColgp import TColgp_Array2OfPnt
from OCP.TColStd import TColStd_Array2OfReal
from OCP.gp import gp_Pnt
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
L, FLANGE, SOCKET, STOP = 119.40, 30.14, 22.35, 32.225
PITCH, MAJOR, MINOR, REF, TAPER = 4.,20.,18.75,110.,.030
HOLE, HZ, DEPTH = 7.10,24.45,1.55
R, HALF, ANG = 13.50, 12.25, .625
V,W = cq.Vector,cq.Workplane
def solid(faces):
    s=cq.Solid.makeSolid(cq.Shell.makeShell(faces))
    if s.Volume()<0: s=cq.Solid(s.wrapped.Reversed())
    assert s.isValid()
    return s

def sleeve():
    # Повышение степени рациональной дуги. Смещение вдоль X затухает
    # с нулевыми первой и второй производными по всем четырём краям.
    faces=[]
    for center,alpha,sgn in [(0,ANG,1),(pi/2,pi/2-ANG,0),(pi,ANG,-1),(3*pi/2,pi/2-ANG,0)]:
        p=TColgp_Array2OfPnt(1,9,1,9); w=TColStd_Array2OfReal(1,9,1,9)
        # Bernstein coefficients for (1-t²)^3, t in [-1,1]
        B=[0,0,0,64/56,128/70,64/56,0,0,0]
        for i in range(9):
            k=[comb(2,j)*comb(6,i-j)/comb(8,i) if 0<=i-j<=6 else 0 for j in range(3)]
            wt=k[0]+k[1]*cos(alpha)+k[2]
            u=R*((k[0]+k[2])*cos(alpha)+k[1]); v=R*(k[2]-k[0])*sin(alpha)
            for j in range(9):
                scale=1-[0,0,0,0,0,0,.06,.32,.32][j]/R
                dx=sgn*DEPTH*B[i]*B[j]*(1+cos(alpha))/2
                p.SetValue(i+1,j+1,gp_Pnt(((u*cos(center)-v*sin(center))*scale-dx)/wt,
                    (u*sin(center)+v*cos(center))*scale/wt,HZ+HALF*(j/4-1)))
                w.SetValue(i+1,j+1,wt)
        faces.append(cq.Face(BRepBuilderAPI_MakeFace(Geom_BezierSurface(p,w),1e-7).Face()))
    for h in (HZ-HALF,HZ+HALF):
        edges=[e for f in faces for e in f.Edges() if abs(e.Center().z-h)<1e-5]
        faces.append(cq.Face.makeFromWires(cq.Wire.assembleEdges(edges)))
    return solid(faces)

def rev(path):
    return path.close().revolve(360,(0,0),(0,1)).val()
def shaft():
    # Скруглённый бурт. Входная кромка посадки формируется вычитанием.
    b=FLANGE/2
    foot=rev(W('XZ').moveTo(0,0).lineTo(b-2.58,0)
        .threePointArc((b,2.58),(b-.98,4.604))
        .threePointArc((13.657,5.12),(R,5.824)).lineTo(R,HZ-HALF).lineTo(0,HZ-HALF))
    stem=rev(W('XZ').moveTo(0,HZ+HALF).lineTo(R-.32,HZ+HALF)
        .lineTo(R-.32,37.65).threePointArc((13.12728,37.77728),(13.0,37.83))
        .threePointArc((12.87272,37.88272),(12.82,38.01))
        .lineTo(12.59,53.35).threePointArc((12.502,53.562),(12.29,53.65))
        .lineTo(11.27,53.65).lineTo(10.37,99.9).lineTo(10.27,101)
        .lineTo(major(L),L).lineTo(0,L))
    return foot.fuse(sleeve(),stem)
def major(z):return MAJOR/2+(REF-z)*TAPER

def ribs():
    # Два боковых пояса образуют четыре продольные кромки.
    def rail(w,h,y):
        a=W('XY').workplane(offset=52).center(0,y).rect(w,h).extrude(49)
        return a.edges('|Z').fillet(.55).val()
    side=rail(14.9,4.1,8.9)
    # Уклон плоских граней
    clip=W('YZ').polyline([(0,51),(10.94,51),(10.1,101),(0,101)]).close().extrude(20,both=True).val()
    side=side.intersect(clip)
    mid=rail(4.05,5,10)
    envelope=rev(W('XZ').moveTo(0,51).lineTo(12.48,51).lineTo(11.68,97.15)
        .threePointArc((11.64,97.46),(11.52,97.75)).lineTo(10.14,100).lineTo(0,100))
    return [p.intersect(envelope) for p in (side,side.mirror('XZ'),mid.rotate((0,0,0),(0,0,1),90),mid.rotate((0,0,0),(0,0,1),-90))]
def button():
    pad=W('YZ',origin=(8,0,54.35)).slot2D(13.35,7.25,90).extrude(11).val()
    plane=W('XZ').polyline([(5,45),(17.62,45),(15.42,63),(5,63)]).close().extrude(10,both=True).val()
    pad=pad.intersect(plane)
    return pad.fillet(.65,[e for e in pad.Edges() if e.Center().x>15])
def slot():
    # Сквозная U-прорезь только на стороне кнопки
    return (W('YZ').moveTo(-7.4,91.1).lineTo(-5.55,50.1)
        .threePointArc((0,44.55),(5.55,50.1)).lineTo(7.4,91.1)
        .lineTo(5.42,91.1).lineTo(3.52,51.15)
        .threePointArc((0,47.63),(-3.52,51.15)).lineTo(-5.42,91.1)
        .close().extrude(22).val())
def bore():
    # Между видимыми сечениями принят единый конус без скрытых канавок
    a=SOCKET/2
    return rev(W('XZ').moveTo(0,-1).lineTo(a+.65,-1).lineTo(a+.65,0)
        .threePointArc((a+.19,.19),(a,.65)).lineTo(a,STOP)
        .lineTo(8.50,STOP).lineTo(7.0,L).lineTo(7.0,L+1).lineTo(0,L+1))

def groove():
    # Правая спираль. Линейчатые грани между четырьмя соосными
    # направляющими. Плавное увеличение глубины на входе.
    start,end=100.9,L+1.7
    n=round((end-start)/PITCH*36)
    t=[i/n for i in range(n+1)]
    curves=[]; caps=[[],[]]
    for dz,dr in [(-1.21,.38),(-.60,(MINOR-MAJOR)/2),(.60,(MINOR-MAJOR)/2),(1.21,.38)]:
        points=[]
        for u in t:
            h=start+u*(end-start)
            phi=2*pi*(h-103.55)/PITCH
            f=min(1,(h-start)/1.5)
            a=major(h+dz)+dr+(.77*(1-f*f*(3-2*f)) if dr<0 else 0)
            points.append(V(a*cos(phi),a*sin(phi),h+dz))
        curves.append(cq.Edge.makeSpline(points,parameters=t,tol=1e-7))
        caps[0].append(points[0]);caps[1].append(points[-1])
    faces=[cq.Face.makeRuledSurface(curves[i-1].trim(j/22,(j+1)/22),curves[i].trim(j/22,(j+1)/22)) for i in range(4) for j in range(22)]
    return solid(faces+[cq.Face.makeFromWires(cq.Wire.makePolygon(c,close=True)) for c in caps])
def build():
    s=shaft()
    for item in ribs()+[button()]: s=s.fuse(item)
    s=s.cut(bore()).cut(slot()).cut(cq.Solid.makeCylinder(HOLE/2,44,V(-22,0,HZ),V(1,0,0)))
    s=s.cut(groove()).clean()
    assert len(s.Solids())==1 and s.isValid()
    return s.Solids()[0]
if __name__=='__main__':
    part=build()
    filename=str(Path(__file__).with_suffix('.step'))
    cq.exporters.export(part,filename)
    result=cq.importers.importStep(filename).val()
    assert result.isValid() and len(result.Solids())==1
    print(filename, result.Volume(),result.BoundingBox().zlen)
