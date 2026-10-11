"""Build the receiver optical bench in FreeCAD. Not an arm payload release."""
import os, math, json
import FreeCAD as App
import FreeCADGui as Gui
import Part, MeshPart
V=App.Vector
ROOT=os.path.dirname(os.path.abspath(__file__))
HOLES=[(-49,38),(49,38),(-49,-38),(49,-38)]
PCB=[(-45,-45),(-45,-43),(-51,-43),(-53,-41),(-53,-35),(-51,-33),(-45,-33),(-45,33),(-51,33),(-53,35),(-53,41),(-51,43),(-45,43),(-45,45),(45,45),(45,43),(51,43),(53,41),(53,35),(51,33),(45,33),(45,-33),(51,-33),(53,-35),(53,-41),(51,-43),(45,-43),(45,-45)]

def cyl(r,z,h,x=0,y=0): return Part.makeCylinder(r,h,V(x,y,z))
def ring(ro,ri,z,h,x=0,y=0): return cyl(ro,z,h,x,y).cut(cyl(ri,z-1,h+2,x,y))
def box(x,y,z,dx,dy,dz): return Part.makeBox(dx,dy,dz,V(x,y,z))
def union(ss): return ss[0].multiFuse(ss[1:]).removeSplitter() if len(ss)>1 else ss[0]
def holes(s,pts,r,z,h): return s.cut(Part.makeCompound([cyl(r,z,h,x,y) for x,y in pts])).removeSplitter()
def hexnut(x,y,z,af,h,bore):
    rr=af/math.sqrt(3)
    pts=[V(x+rr*math.cos(i*math.pi/3),y+rr*math.sin(i*math.pi/3),z) for i in range(6)]
    return Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,h)).cut(cyl(bore,z-1,h+2,x,y))
def bar(a,b,w,z,h):
    dx=b[0]-a[0];dy=b[1]-a[1];l=math.hypot(dx,dy)
    s=box(0,-w/2,z,l,w,h)
    s.rotate(V(),V(0,0,1),math.degrees(math.atan2(dy,dx)))
    s.translate(V(a[0],a[1],0))
    return union([s,cyl(w/2,z,h,*a),cyl(w/2,z,h,*b)])
def spider(z):
    arms=[bar((math.copysign(22,x),math.copysign(17,y)),(x,y),6,z,3) for x,y in HOLES]
    return holes(union(arms+[cyl(3.5,z,3,x,y) for x,y in HOLES]),HOLES,1.7,z-1,5)

class Parameters:
    def __init__(self,o): o.Proxy=self
    def execute(self,o): self.place(o)
    def onChanged(self,o,prop):
        if prop in ('RearGap','DetectorHeightAbovePCB'): self.place(o)
    def place(self,o):
        if not all(hasattr(o,k) for k in ('RearGap','DetectorHeightAbovePCB')): return
        rear=1.6+float(o.DetectorHeightAbovePCB)+float(o.RearGap)
        for f in o.Document.Objects:
            if hasattr(f,'FollowsLens') and f.FollowsLens: f.Placement.Base=V(0,0,rear)
    def dumps(self): return None
    def loads(self,state): pass

def build():
    if 'ReceiverOpticsBench' in App.listDocuments():
        raise RuntimeError('ReceiverOpticsBench already open; inspect instead of replacing it')
    d=App.newDocument('ReceiverOpticsBench');d.Label='Receiver optics | adjustable bench prototype'
    p=d.addObject('App::FeaturePython','OpticalParameters')
    p.addProperty('App::PropertyFloatConstraint','RearGap','Optics','Lens flat rear to assumed active detector plane, mm').RearGap=(24,18,30,.1)
    p.addProperty('App::PropertyFloatConstraint','DetectorHeightAbovePCB','Optics','Provisional active plane, NOT measured die height, mm').DetectorHeightAbovePCB=(3.2,2.7,3.7,.1)
    p.addProperty('App::PropertyString','Status','Optics').Status='BENCH PROTOTYPE: detector plane, print fits, lens/filter and optical response require verification; not arm payload approved'
    Parameters(p)
    group=d.addObject('App::Part','OpticalBench')
    features=[]
    def add(name,label,s,printable=False,moving=False,color=(.7,.72,.75),kind='Purchased'):
        if s.isNull() or not s.isValid(): raise ValueError('Invalid shape '+name)
        o=d.addObject('PartDesign::Feature',name);o.Label=label;o.Shape=s;group.addObject(o)
        o.addProperty('App::PropertyBool','Printable','Manufacturing').Printable=printable
        o.addProperty('App::PropertyBool','FollowsLens','Assembly').FollowsLens=moving
        o.addProperty('App::PropertyString','PartKind','Manufacturing').PartKind='Printed' if printable else kind
        o.ViewObject.ShapeColor=color;features.append(o);return o
    blue=(.18,.4,.62);dark=(.16,.18,.2);metal=(.75,.76,.79)
    base=box(-55,-44,-12,110,88,4).cut(box(-43,-32,-13,86,64,6))
    base=holes(base,HOLES,1.7,-13,6)
    add('BenchFrame','Print | open bench support frame',base,True,color=blue)
    pts=[V(x,y,0) for x,y in PCB]
    pcb=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,1.6))
    add('ReceiverPCB','Receiver PCB | mechanical outline, assumed 1.6 mm FR4',holes(pcb,HOLES,1.6,-1,4),color=(.1,.48,.28),kind='Reference')
    for row in range(4):
        for col in range(4):
            x=-12+col*8;y=12-row*8
            add('Pixel%02d'%(row*4+col),'P%02d | BPW34 package envelope'%(row*4+col),box(x-2.7,y-2.15,1.6,5.4,4.3,3.2),color=(.2,.22,.24),kind='Reference')
    add('SignalHeader','J1 | mating header/cable clearance reference',box(-30.32,-43.04,1.6,40.64,5.08,10),color=dark,kind='Reference')
    add('PowerHeader','J2 | power connector clearance reference',box(37.96,-44.24,1.6,5.08,5.08,10),color=dark,kind='Reference')
    lower=union([ring(30,25.5,1.6,3),ring(27.5,25.5,4.6,14.2),spider(1.6)])
    lower=lower.cut(cyl(25.5,0,22)).removeSplitter()
    add('LowerShroud','Print | fixed lower shroud and PCB clamp',lower,True,color=dark)
    screwpts=[(33*math.cos(t*2*math.pi/3),33*math.sin(t*2*math.pi/3)) for t in range(3)]
    carrier=union([ring(29.7,24.5,-3,3),ring(29,25.25,0,4.2),spider(-3)]+[cyl(4.5,-3,7.2,x,y) for x,y in screwpts])
    carrier=holes(carrier,screwpts,1.1,-7,14)
    # Three straight-cut cushions replace the fragile 0.7 mm-wide gasket ring.
    pad_angles=[60,180,300]
    for angle in pad_angles:
        pocket=box(24.5,-2.7,3,2.4,5.4,1.3)
        pocket.rotate(V(),V(0,0,1),angle)
        carrier=carrier.cut(pocket).removeSplitter()
    add('LensCarrier','Print | adjustable lens carrier',carrier,True,True,blue)
    tube=holes(union([ring(29.7,27.8,-17.5,14.5)]+[cyl(4.5,-5,2,x,y) for x,y in screwpts]),screwpts,1.1,-6,5)
    add('UpperShroud','Print | removable upper telescoping tube',tube,True,True,dark)
    # Plano-convex lens: flat rear at z=0; convex vertex at z=12.
    lens=cyl(25,0,12).common(Part.makeSphere(39.24,V(0,0,12-39.24)))
    o=add('Lens','Edmund 48-795 | nominal optical solid',lens,moving=True,color=(.6,.83,.94));o.ViewObject.Transparency=65
    retainer=holes(union([ring(29,24.5,4.2,2)]+[cyl(4.5,4.2,2,x,y) for x,y in screwpts]),screwpts,1.1,2,6)
    add('LensRetainer','Print | removable lens retainer',retainer,True,True,blue)
    for i,angle in enumerate(pad_angles,1):
        pad=box(24.5,-2.5,3,2,5,1.2)
        pad.rotate(V(),V(0,0,1),angle)
        pad=pad.cut(lens).removeSplitter()
        add('LensCushion%d'%i,'Cut | 2 x 5 mm silicone foam pad, McMaster 86235K62, 1/16 inch free thickness',pad,moving=True,color=(.9,.9,.9),kind='Cut from purchased sheet')
    for i,(x,y) in enumerate(HOLES,1):
        add('Rod%d'%i,'M3 threaded rod | cut 70 mm',cyl(1.5,-18,70,x,y))
        add('PCBSpacer%d'%i,'Print | PCB support spacer 8 mm',ring(3,1.7,-8,8,x,y),True,color=blue)
        for suffix,z,h,typ,mov in [('BaseWasher',-12.5,.5,'washer',False),('BaseNut',-14.9,2.4,'nut',False),
            ('PCBWasher',4.6,.5,'washer',False),('PCBNut',5.1,2.4,'nut',False),
            ('FocusLowerNut',-5.9,2.4,'nut',True),('FocusLowerWasher',-3.5,.5,'washer',True),
            ('FocusUpperWasher',0,.5,'washer',True),('FocusUpperNut',.5,2.4,'nut',True)]:
            s=ring(3.5,1.6,z,h,x,y) if typ=='washer' else hexnut(x,y,z,5.5,h,1.5)
            add(suffix+str(i),'M3 '+suffix,s,moving=mov)
    for i,(x,y) in enumerate(screwpts,1):
        # 16 mm under-head screw clamps retainer, carrier and tube flange.
        screw=union([cyl(1,-9.5,16,x,y),cyl(1.9,6.5,2,x,y)])
        add('RetainerScrew%d'%i,'M2 x 16 socket screw | thread/drive simplified',screw,moving=True)
        add('RetainerTopWasher%d'%i,'M2 washer 5 OD x 0.3',ring(2.5,1.1,6.2,.3,x,y),moving=True)
        add('RetainerBottomWasher%d'%i,'M2 washer 5 OD x 0.3',ring(2.5,1.1,-5.3,.3,x,y),moving=True)
        add('RetainerNut%d'%i,'M2 hex nut 4 AF x 1.6',hexnut(x,y,-6.9,4,1.6,1),moving=True)
    p.Proxy.place(p);d.recompute()
    for o in features: o.ViewObject.Visibility=True
    group.ViewObject.Visibility=True
    Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll()
    return d,features

def validate(d,features):
    def world(o):
        s=o.Shape.copy();s.Placement=o.getGlobalPlacement();return s
    result={'status':'BENCH_PROTOTYPE','invalid':[], 'collisions':[], 'sampled_gaps_mm':[18,24,30], 'contacts':[]}
    for o in features:
        if not o.Shape.isValid() or len(o.Shape.Solids)!=1: result['invalid'].append(o.Name)
    p=d.OpticalParameters
    for gap in result['sampled_gaps_mm']:
        p.RearGap=gap;p.Proxy.place(p)
        ss=[(o,world(o)) for o in features]
        for i,(a,sa) in enumerate(ss):
            ba=sa.BoundBox
            for b,sb in ss[i+1:]:
                bb=sb.BoundBox
                if all(min(getattr(ba,axis+'Max'),getattr(bb,axis+'Max'))-max(getattr(ba,axis+'Min'),getattr(bb,axis+'Min'))>1e-5 for axis in 'XYZ'):
                    volume=sa.common(sb).Volume
                    if volume>1e-5:result['collisions'].append({'gap':gap,'a':a.Name,'b':b.Name,'volume_mm3':volume})
        pairs=[('Lens','LensCarrier'),('UpperShroud','LensCarrier')]
        for i in range(1,4):
            pairs.extend([('Lens','LensCushion%d'%i),('LensCushion%d'%i,'LensRetainer'),('LensCushion%d'%i,'LensCarrier')])
        for i in range(1,4):
            pairs.extend([('RetainerTopWasher%d'%i,'LensRetainer'),('RetainerBottomWasher%d'%i,'UpperShroud'),('RetainerNut%d'%i,'RetainerBottomWasher%d'%i)])
        for i in range(1,5):
            pairs.extend([('BenchFrame','PCBSpacer%d'%i),('PCBSpacer%d'%i,'ReceiverPCB'),('ReceiverPCB','LowerShroud'),
                          ('FocusLowerWasher%d'%i,'LensCarrier'),('LensCarrier','FocusUpperWasher%d'%i)])
        lookup=dict((o.Name,s) for o,s in ss)
        for a,b in pairs:
            result['contacts'].append({'gap':gap,'a':a,'b':b,'distance_mm':lookup[a].distToShape(lookup[b])[0]})
    p.RearGap=24;p.Proxy.place(p);d.recompute()
    result['feature_count']=len(features)
    result['minimum_telescope_overlap_mm']=1.5
    result['radial_telescope_clearance_mm']=.3
    result['limitations']=['Components are envelopes, not exact populated board models','1.6 mm board thickness and active-plane height are assumptions','No threads, screw drives, foam compression physics or print compensation','No optical performance, opacity or payload validation']
    return result

def export(d,features,report):
    out=os.path.join(ROOT,'output','optics_bench');os.makedirs(out,exist_ok=True)
    if (report['invalid'] or report['collisions'] or any(c['distance_mm']>1e-5 for c in report['contacts'])
        or any(r['invalid'] or r['collisions'] or r['contact_failures'] for r in report.get('detector_height_extremes',[]))):
        raise ValueError('Geometry checks failed: '+json.dumps(report))
    d.saveAs(os.path.join(out,'ReceiverOpticsBench.FCStd'))
    stl=os.path.join(out,'stl');os.makedirs(stl,exist_ok=True);manifest=[]
    for o in features:
        if not o.Printable:continue
        s=o.Shape.copy();s.Placement=App.Placement()
        if o.Name=='UpperShroud':s.rotate(V(),V(1,0,0),180)
        s.translate(V(0,0,-s.BoundBox.ZMin))
        mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.08,AngularDeflection=.15,Relative=False)
        closed=mesh.isSolid()
        if not closed:raise ValueError('Non-watertight mesh '+o.Name)
        path=os.path.join(stl,o.Name+'.stl');mesh.write(path)
        manifest.append({'name':o.Name,'file':o.Name+'.stl','watertight':closed,'volume_mm3':o.Shape.Volume})
    report['print_meshes']=manifest
    with open(os.path.join(out,'verification.json'),'w') as f:json.dump(report,f,indent=2)
    with open(os.path.join(out,'bom.json'),'w') as f:json.dump([{'name':o.Name,'label':o.Label,'kind':o.PartKind} for o in features],f,indent=2)
    # Explicit world placement avoids losing App::Part transforms in STEP export.
    import Import
    temp=App.newDocument('OpticsStepExport');flat=[]
    for o in features:
        f=temp.addObject('Part::Feature',o.Name);f.Label=o.Label;s=o.Shape.copy();s.Placement=o.getGlobalPlacement();f.Shape=s;flat.append(f)
    Import.export(flat,os.path.join(out,'ReceiverOpticsBench.step'))
    App.closeDocument(temp.Name);App.setActiveDocument(d.Name)
    Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll()
    Gui.activeDocument().activeView().saveImage(os.path.join(out,'preview.png'),1400,1100,'Current')
    return out
