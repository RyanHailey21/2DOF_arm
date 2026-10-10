import FreeCAD as App
import Part
import math

V = App.Vector
Y = V(0,1,0)
X = V(1,0,0)
Z = V(0,0,1)

def box(x,y,z,dx,dy,dz):
    return Part.makeBox(dx,dy,dz,V(x,y,z))

def cy(r,y,h,x=0,z=0):
    return Part.makeCylinder(r,h,V(x,y,z),Y)

def fuse(shapes):
    return shapes[0].multiFuse(shapes[1:]).removeSplitter() if len(shapes)>1 else shapes[0]

def cut(shape, tools):
    return shape.cut(Part.makeCompound(tools)).removeSplitter() if tools else shape

def ring(ro,ri,y,h,x=0,z=0):
    return cy(ro,y,h,x,z).cut(cy(ri,y-1,h+2,x,z))

def bolt_holes_y(pcd,diam,y,h,x=0,z=0):
    return [cy(diam/2,y,h,x+pcd/2*math.cos(i*math.pi/2),z+pcd/2*math.sin(i*math.pi/2)) for i in range(4)]

def capsule_slot_z(x,y,z,travel,diam,h):
    r=diam/2
    return fuse([box(x-travel,y-r,z,2*travel,diam,h),
        Part.makeCylinder(r,h,V(x-travel,y,z)),Part.makeCylinder(r,h,V(x+travel,y,z))])

def dshaft(y,h,x,z,r=1.5,flat=1.0):
    return cy(r,y,h,x,z).cut(box(x+flat,y-1,z-2,3,h+2,4))
