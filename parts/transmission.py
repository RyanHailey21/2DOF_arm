from .common import *
import cad_config as C

def pulley(teeth,y,x=0,z=0,pinion=False,bore=5.5):
    rp=teeth/math.pi
    ro=rp-0.254
    # Nominal rounded GT2 grooves. FDM fit needs a physical belt coupon.
    body=cy(ro,y+1,7,x,z)
    tools=[]
    for i in range(teeth):
        a=2*math.pi*i/teeth
        rg=ro-0.75+0.555
        tools.append(cy(0.555,y+0.5,8,x+rg*math.cos(a),z+rg*math.sin(a)))
    body=cut(body,tools)
    body=fuse([body,cy(ro+1.2,y,1,x,z),cy(ro+1.2,y+8,1,x,z)])
    if pinion:
        body=body.fuse(cy(4.5,y+9,3,x,z)).removeSplitter()
        # D-bore with 0.15 mm radial and flat clearance.
        body=body.cut(dshaft(y-1,14,x,z,1.65,1.15))
        # Offset toward the flange so the 3 mm tapped envelope does not
        # break tangentially through the collar's top face (non-manifold STL).
        body=body.cut(Part.makeCylinder(1.5,6,V(x+1,y+10,z),X))
    else:
        body=cut(body,[cy(bore/2,y-1,11,x,z)]+bolt_holes_y(20,3.4,y-1,11,x,z))
    return body

def belt(c1,c2,y):
    # Smooth pitch-line envelope (teeth omitted); 0.5 mm radial clearance to tooth tips.
    x1,z1=c1; x2,z2=c2
    dx,dz=x2-x1,z2-z1
    c=math.hypot(dx,dz); ux,uz=dx/c,dz/c
    a=math.asin((48/math.pi-16/math.pi)/c)
    def path(r,R):
        normals=[]
        for s in (1,-1):
            normals.append((-math.sin(a)*ux+s*math.cos(a)*(-uz),-math.sin(a)*uz+s*math.cos(a)*ux))
        n1,n2=normals
        A=V(x1+r*n1[0],y,z1+r*n1[1]); B=V(x2+R*n1[0],y,z2+R*n1[1])
        D=V(x1+r*n2[0],y,z1+r*n2[1]); E=V(x2+R*n2[0],y,z2+R*n2[1])
        mid_big=V(x2+R*ux,y,z2+R*uz)
        mid_small=V(x1-r*ux,y,z1-r*uz)
        return Part.Wire([Part.makeLine(A,B),Part.Arc(B,mid_big,E).toShape(),Part.makeLine(E,D),Part.Arc(D,mid_small,A).toShape()])
    inner=Part.Face(path(16/math.pi+0.25,48/math.pi+0.25))
    outer=Part.Face(path(16/math.pi+1.35,48/math.pi+1.35))
    return outer.cut(inner).extrude(V(0,6,0))
