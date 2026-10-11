"""AS5600 prototype: fixed board mounts, rotating hollow journals and keyed inserts.

Unknown board thickness and magnet dimensions are editable assumptions, not supplier data.
"""
from .common import *
OUTBOARD=8.0

def slot_y(x,z,y,h,travel=2,axis='x',diam=3.4):
    r=diam/2
    if axis=='x':
        return fuse([box(x-travel,y,z-r,2*travel,h,diam),cy(r,y,h,x-travel,z),cy(r,y,h,x+travel,z)])
    return fuse([box(x-r,y,z-travel,diam,h,2*travel),cy(r,y,h,x,z-travel),cy(r,y,h,x,z+travel)])

def dsection(r,flat,y,h):
    return cy(r,y,h).cut(box(flat,y-1,-r-1,r+1,h+2,2*r+2))

def sleeve(joint):
    # Journal carries the outboard support load; ID 6 clears the fixed 5 mm shaft.
    flange_y=9.5 if joint=='shoulder' else 14.0
    s=fuse([cy(14.5,flange_y,3),ring(6,3,flange_y,30.5+OUTBOARD-flange_y),cy(9,30.5+OUTBOARD,6.5)])
    # M3 heat-set inserts sit flush in this flange; nuts cannot fit beside the fork.
    # 4.3 mm pilot assumes a 4.6 mm OD x 3 mm insert and requires a fit coupon.
    tools=bolt_holes_y(20,4.3,flange_y-1,5)
    tools += [cy(3,flange_y-1,31.5+OUTBOARD-flange_y),dsection(4.15,3.15,30.5+OUTBOARD,7.5),
        Part.makeCylinder(1.5,7,V(3,33.75+OUTBOARD,0),X)]
    return cut(s,tools)

def insert(p):
    # D-shaped shank positively couples the removable cup to the sleeve.
    depth=p.EncoderMagnetThickness.Value
    if depth<=0 or depth>5: raise ValueError('Magnet thickness must be >0 and <=5 mm')
    if not 2<=p.EncoderMagnetDiameter.Value<=8: raise ValueError('Magnet diameter must be 2-8 mm')
    # Taper supports the cup when printing shank-down.
    s=fuse([dsection(4,3,31+OUTBOARD,6),
        Part.makeCone(4.5,6,2,V(0,37+OUTBOARD,0),Y),cy(6,39+OUTBOARD,depth)])
    return s.cut(cy((p.EncoderMagnetDiameter.Value+0.3)/2,39+OUTBOARD,depth+1))

def mount(p,joint):
    # Two independent plates: slots on the fixed plate adjust X, tray slots adjust Z.
    plate=cut(box(-27,53+OUTBOARD,-18,54,3,36),[box(-15,52+OUTBOARD,-13,30,5,26)])
    plate=cut(plate,[slot_y(x,0,52+OUTBOARD,5) for x in (-20,20)])
    if joint=='shoulder':
        # Raised bolt seats clear the moving carriage heads near horizontal.
        # The left drop joins the existing cable-side arm without occupying
        # the carriage's positive-X sweep.
        root=fuse([box(-20,26.5,-23,33,3,14),box(-20,26.5,-29,8,3,20)])
        root=cut(root,[cy(1.7,25.5,5,x,-16) for x in (-8,8)])
        additions=[root]
        # One wide left-side arm avoids the motor's sweep on the right side.
        additions.extend([box(-20,29.5,-29,8,26.5+OUTBOARD,4),box(-20,53+OUTBOARD,-29,8,3,15)])
    else:
        root=cut(box(-35,24,-1,24,3,14),[cy(1.7,23,5,x,6) for x in (-26,-18)])
        additions=[root,box(-35,27,-1,4,29+OUTBOARD,14),box(-33,53+OUTBOARD,10,8,3,6)]
    return fuse([plate]+additions)

def positions(p,joint):
    gap=getattr(p,joint.title()+'EncoderGap').Value
    if not 0.5<=gap<=3: raise ValueError('EncoderGap must be 0.5-3 mm')
    # Magnet front is y=39+thickness; board faces the magnet with the chip side.
    front=39+OUTBOARD+p.EncoderMagnetThickness.Value+gap+p.EncoderChipHeight.Value
    return front,front+p.EncoderBoardThickness.Value

def tray(p,joint):
    front,back=positions(p,joint)
    rear=back+1.4
    if rear+3>52.5+OUTBOARD: raise ValueError('PCB stack too tall for mount; increase bracket depth')
    s=cut(box(-16,rear,-16,32,3,32),[box(-10,rear-1,-6,20,5,12)])
    additions=[s,box(-25,rear,-5,9,3,10),box(16,rear,-5,9,3,10)]
    # Simple four-screw support; 17 mm pitch is provisional for this 23 mm board.
    pitch=p.EncoderHolePitch.Value/2
    for x in (-pitch,pitch):
        for z in (-pitch,pitch): additions.append(cy(4,back,1.4,x,z))
    shape=fuse(additions)
    tools=[slot_y(x,0,rear-1,5,axis='z') for x in (-20,20)]
    tools += [cy(1.7,back-1,6,x,z) for x in (-pitch,pitch) for z in (-pitch,pitch)]
    return cut(shape,tools)

def board(p,joint):
    front,back=positions(p,joint)
    pitch=p.EncoderHolePitch.Value/2
    s=fuse([box(-11.5,front,-11.5,23,p.EncoderBoardThickness.Value,23),
        box(-3,front-p.EncoderChipHeight.Value,-2.5,6,p.EncoderChipHeight.Value,5)])
    return cut(s,[cy(1.7,front-1,back-front+2,x,z) for x in (-pitch,pitch) for z in (-pitch,pitch)])

def magnet(p):
    return cy(p.EncoderMagnetDiameter.Value/2,39+OUTBOARD,p.EncoderMagnetThickness.Value)

def local_shift(shape,p,joint,moving=False,adjust=False):
    if not moving:
        x=0 if joint=='shoulder' else p.UpperLength.Value
        z=p.ShoulderHeight.Value if joint=='shoulder' else 0
        if adjust:
            if abs(getattr(p,joint.title()+'EncoderX').Value)>2 or abs(getattr(p,joint.title()+'EncoderZ').Value)>2:
                raise ValueError('Encoder alignment adjustment is limited to +/-2 mm')
            x+=getattr(p,joint.title()+'EncoderX').Value
            z+=getattr(p,joint.title()+'EncoderZ').Value
        shape=shape.transformGeometry(App.Placement(V(x,0,z),App.Rotation()).toMatrix())
    return shape

def ensure_parameters(p):
    for name,value in [('EncoderHolePitch',17),('EncoderMagnetDiameter',6),('EncoderMagnetThickness',2.5),
        ('EncoderBoardThickness',1.6),('EncoderChipHeight',1.5),
        ('ShoulderEncoderGap',2),('ElbowEncoderGap',2)]:
        if name not in p.PropertiesList:
            p.addProperty('App::PropertyLength',name,'Encoder assumptions').__setattr__(name,value)
    for name in ('ShoulderEncoderX','ShoulderEncoderZ','ElbowEncoderX','ElbowEncoderZ'):
        if name not in p.PropertiesList:
            p.addProperty('App::PropertyDistance',name,'Encoder alignment').__setattr__(name,0)
