from .common import *
import cad_config as C

def stand(p):
    h=p.ShoulderHeight.Value
    s=fuse([box(-72,-33,0,108,86,6),
        box(-14,-26,5,28,6,h-5),cy(14,-26,6,0,h),
        box(-14,20,5,28,6,h-5),cy(14,20,6,0,h),
        box(-66,18,5,42,12,h-16),
        box(-66,12,h-16,42,20,5)])
    # External triangular ribs support the tower roots without entering
    # the rotating stack. Slight overlap avoids tangent-only unions.
    ribs=[]
    for x in (-12,8):
        for root,foot in ((-25.5,-32),(25.5,40)):
            # Outboard motor shelf sweeps above the positive-Y ribs.
            top=24 if root>0 else 35
            points=[V(x,root,5),V(x,foot,5),V(x,root,min(top,h-20))]
            ribs.append(Part.Face(Part.makePolygon(points+[points[0]])).extrude(V(4,0,0)))
    s=fuse([s]+ribs)
    tools=[cy(p.PivotBore.Value/2,-28,9,0,h),cy(6.15,19,9,0,h)]
    tools += [cy(1.7,19,9,x,h-22) for x in (-8,8)]
    for x in (-61,25):
        for y in (-23,43):
            tools.append(Part.makeCylinder(2.75,8,V(x,y,-1)))
    # Anchor the fixed slots at the nominal belt center, not the adjusted
    # motor position, so ShoulderCenter can represent carriage travel.
    for x in (-C.SHOULDER_CENTER-12,-C.SHOULDER_CENTER+12):
        tools.append(capsule_slot_z(x,16.2,h-18,p.TensionTravel.Value,3.4,9))
    s=cut(s,tools)
    # Internal tower and motor-pedestal roots; leave the print bed and
    # all mounting-hole seating faces flat.
    return fillet_at(s,2,[(0,-20,6),(0,20,6),(-45,18,6),(-45,30,6)])
