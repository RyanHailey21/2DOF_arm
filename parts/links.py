from .common import *
import cad_config as C

def motor_x(p):
    return p.UpperLength.Value-math.sqrt(p.ElbowCenter.Value**2-C.ELBOW_MOTOR_Z**2)

def upper(p):
    L=p.UpperLength.Value
    mx=L-math.sqrt(C.center_for_belt(228)**2-C.ELBOW_MOTOR_Z**2)
    # Slot clears all of the distal beam: only two fork cheeks remain after x=L-25.
    shape=fuse([cy(15.5,-18.5,12),box(0,-18.5,-10,L-25,12,20),
        box(L-40,-18.5,9,15,42,7),
        box(L-25,-12.5,-9,25,6,18),cy(14,-12.5,6,L,0),
        box(L-40,17.5,-9,40,6,25),cy(14,17.5,6,L,0)])
    tools=[cy(4,-20,16),cy(4,-14,9,L,0),cy(7,16.5,8,L,0)]
    tools += [cy(1.7,16.5,8,L+x,6) for x in (-26,-18)]
    tools+=bolt_holes_y(20,3.4,-20,16)
    tools+=bolt_holes_y(20,6.2,-18.6,6.6)
    for z in (-6,6):
        tools.append(cy(1.7,-20,16,mx+15,z))
    # Rounded weight-reduction window, safely proximal to the fork bridge.
    if L>=90:
        window=fuse([box(48,-20,-4,L-86,16,8),cy(4,-20,16,48,0),cy(4,-20,16,L-38,0)])
        tools.append(window)
    shape=cut(shape,tools)
    hub_transition=math.sqrt(15.5**2-10**2)
    return fillet_at(shape,2,[(hub_transition,-12.5,-10),
        (hub_transition,-12.5,10),(L-40,-12.5,10)])

def proximal_motor_bracket(p):
    # Removable carrier. It docks at two M3 holes on the shoulder-side beam.
    # Clamping the motor can places the entire saddle outboard of the base tower.
    mx=p.UpperLength.Value-math.sqrt(C.center_for_belt(228)**2-C.ELBOW_MOTOR_Z**2)
    s=fuse([box(mx+6,-6,-10,18,3,20),
        box(mx+10,-3,-3,13,37.2,6),
        box(mx+17,28.2,-36,6,6,39),
        box(mx-17,26,-36,40,22.2,3)])
    tools=[cy(1.7,-7,6,mx+15,z) for z in (-6,6)]
    for x in (mx-12,mx+12):
        tools.append(capsule_slot_z(x,30.5,-38,p.TensionTravel.Value,3.4,8))
    s=cut(s,tools)
    # Small radius preserves the nearby M3 holes and docking face.
    s=fillet_at(s,1,[(mx+16.5,-3,-3),(mx+16.5,-3,3)])
    return cut(s,[cy(3.6,-3,5,mx+15,z) for z in (-6,6)])

def forearm(p):
    L=p.ForearmLength.Value
    shape=fuse([cy(15.5,-5,8),box(0,-5,-6,L-5,8,12),
        Part.makeCylinder(13,6,V(L-6,-1,0),X)])
    tools=[cy(4,-7,12)]+bolt_holes_y(20,3.4,-7,12)
    tools+=bolt_holes_y(20,6.2,-5.1,4.6)
    # Rounded central opening leaves 3.5 mm upper/lower rails and solid
    # material around both end interfaces. It is not a strength rating.
    if L>=70:
        tools.append(fuse([box(24,-7,-2.5,L-46,12,5),
            cy(2.5,-7,12,24,0),cy(2.5,-7,12,L-22,0)]))
    tools.append(Part.makeCylinder(3,8,V(L-7,-1,0),X))
    for i in range(4):
        a=math.pi/4+i*math.pi/2
        tools.append(Part.makeCylinder(1.7,8,V(L-7,-1+9*math.cos(a),9*math.sin(a)),X))
    shape=cut(shape,tools)
    hub_transition=math.sqrt(15.5**2-6**2)
    return fillet_at(shape,2,[(hub_transition,-1,-6),(hub_transition,-1,6)])
