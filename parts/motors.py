from .common import *

def gearbox(x,z,face):
    return fuse([box(x-6,face,z-5,12,9,10),cy(2,face-0.7,0.7,x,z)])

def motor_can(x,z,face):
    return cy(6,face+9,15,x,z).common(box(x-7,face+8,z-5,14,17,10))

def shaft(x,z,face):
    return dshaft(face-10.7,10,x,z)

def saddle(x,z,face,cap=False,offset=3):
    # 0.2 mm vertical clearance per side: 0.4 mm take-up fits within the
    # 0.5 mm split gap, leaving 0.1 mm before the clamp faces bottom out.
    y=face+offset
    if not cap:
        front_offset=4 if offset==15 else 6
        s=fuse([box(x-16,y-front_offset,z-10,32,12+front_offset,3),box(x-14,y,z-7,28,12,7)])
        s=s.cut(box(x-6.5,y-1,z-5.2,13,14,7))
    else:
        s=box(x-14,y,z+0.5,28,12,8)
        s=s.cut(box(x-6.5,y-1,z-1,13,14,6.2))
    tools=[Part.makeCylinder(1.7,24,V(x+dx,y+6,z-12)) for dx in (-10.25,10.25)]
    if not cap:
        tools += [Part.makeCylinder(1.7,6,V(x+dx,y-(0.5 if offset==15 else 1.5),z-12)) for dx in (-12,12)]
    return cut(s,tools)
