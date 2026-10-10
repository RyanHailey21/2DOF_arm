from .common import *

def stand(p):
    h=p.ShoulderHeight.Value
    s=fuse([box(-72,-33,0,108,86,6),
        box(-14,-26,5,28,6,h-5),cy(14,-26,6,0,h),
        box(-14,20,5,28,6,h-5),cy(14,20,6,0,h),
        box(-66,18,5,42,12,h-16),
        box(-66,12,h-16,42,20,5)])
    tools=[cy(p.PivotBore.Value/2,-28,9,0,h),cy(6.15,19,9,0,h)]
    tools += [cy(1.7,19,9,x,h-22) for x in (-8,8)]
    for x in (-61,25):
        for y in (-23,43):
            tools.append(Part.makeCylinder(2.75,8,V(x,y,-1)))
    for x in (-57,-33):
        tools.append(capsule_slot_z(x,16.2,h-18,p.TensionTravel.Value,3.4,9))
    return cut(s,tools)
