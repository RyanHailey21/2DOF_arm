"""Assembly hardware envelopes. Threads/knurls are omitted, not interference fits.

All positions are in the owning rigid group's coordinates. Separate objects allow
the checker to test each screw, nut, spacer and washer, including within a group.
"""
from .common import *
from . import encoders, links
import cad_config as C


def hex_prism(af, y, height):
    r=af/math.sqrt(3)
    points=[V(r*math.cos(i*math.pi/3),y,r*math.sin(i*math.pi/3)) for i in range(6)]
    return Part.Face(Part.makePolygon(points+[points[0]])).extrude(V(0,height,0))


def shape(spec):
    kind=spec['kind']; a=spec['size']
    if kind=='screw':
        length=a[0]
        s=cy(1.5,0,length).fuse(cy(2.75,-3,3))
        s=s.cut(hex_prism(2.5,-3.1,1.6))
    elif kind=='nut':
        s=hex_prism(5.5,0,2.4).cut(cy(1.5,-1,4.4))
    elif kind=='grub':
        s=cy(1.5,0,a[0]).cut(hex_prism(1.5,a[0]-1.5,2))
    elif kind=='clip':
        # Conservative installed clearance envelope for a 5 mm DIN 471 clip.
        # ID is expanded to the groove diameter; spring detail is omitted.
        s=ring(5.15,2.4,0,0.6).cut(box(0,-1,-1.5,6,3,3))
    else:
        # washer, spacer, bushing, installed insert, adhesive bond line
        s=ring(a[0]/2,a[1]/2,0,a[2])
    s.Placement=App.Placement(V(*spec['pos']),App.Rotation(Y,V(*spec.get('axis',(0,1,0)))))
    # Bake placement into geometry: sampled-motion checks supply group placement.
    return baked(s)


def baked(s):
    placement=s.Placement
    s.Placement=App.Placement()
    return s.transformGeometry(placement.toMatrix())


def specifications(p):
    rows={}
    def add(key,group,kind,pos,size,label,axis=(0,1,0),printable=False):
        rows[key]={'group':group,'kind':kind,'pos':pos,'size':size,
                   'axis':axis,'label':label,'printable':printable}
    def ring_item(key,group,pos,od,id,h,label,kind='washer',printable=False,axis=(0,1,0)):
        add(key,group,kind,pos,(od,id,h),label,axis,printable)
    def through(key,group,x,z,low,high,length,wide=False,washer_od=None):
        od=washer_od or (9 if wide else 7)
        ring_item(key+'FrontWasher',group,(x,low-.5,z),od,3.2,.5,'M3 washer '+str(od)+' OD')
        add(key+'Screw',group,'screw',(x,low-.5,z),(length,),'M3 x '+str(length)+' socket screw')
        ring_item(key+'BackWasher',group,(x,high,z),od,3.2,.5,'M3 washer '+str(od)+' OD')
        add(key+'Nut',group,'nut',(x,high+.5,z),(),'M3 hex nut')
    # Encoders: every board, tray, and bracket has a complete clamped stack.
    for joint,fixed in [('shoulder','GroundAssembly'),('elbow','UpperAssembly')]:
        prefix=joint.title(); x0=0 if joint=='shoulder' else p.UpperLength.Value
        z0=p.ShoulderHeight.Value if joint=='shoulder' else 0
        dx=getattr(p,prefix+'EncoderX').Value; dz=getattr(p,prefix+'EncoderZ').Value
        front,back=encoders.positions(p,joint); rear=back+1.4
        for i,x in enumerate((-20,20),1):
            key=prefix+'Tray'+str(i)
            through(key,fixed,x0+x+dx,z0,rear,56+encoders.OUTBOARD,14,True)
            gap=53+encoders.OUTBOARD-(rear+3)
            if gap<=0: raise ValueError('Encoder tray spacer must have positive thickness')
            ring_item(key+'Spacer',fixed,(x0+x+dx,rear+3,z0),9,3.4,gap,
                      'Encoder tray spacer '+str(round(gap,3))+' mm','spacer',True)
        pitch=p.EncoderHolePitch.Value/2
        for i,(x,z) in enumerate(((x,z) for x in (-pitch,pitch) for z in (-pitch,pitch)),1):
            through(prefix+'PCB'+str(i),fixed,x0+x+dx,z0+z+dz,front,rear+3,10)
        root_x=(-8,8) if joint=='shoulder' else (-26,-18)
        low,high,shim_z=(20,29.5,-16) if joint=='shoulder' else (17.5,27,6)
        for i,x in enumerate(root_x,1):
            key=prefix+'Mount'+str(i)
            through(key,fixed,x0+x,z0+shim_z,low,high,14,washer_od=6)
            ring_item(key+'Shim',fixed,(x0+x,high-3.5,z0+shim_z),6,3.2,.5,'M3 0.5 mm bracket shim')
    # Replaceable bushings and headed, grooved pivot pins.
    for joint,fixed,moving in [('shoulder','GroundAssembly','UpperAssembly'),('elbow','UpperAssembly','ForearmAssembly')]:
        prefix=joint.title(); shoulder=joint=='shoulder'
        x=0 if shoulder else p.UpperLength.Value
        z=p.ShoulderHeight.Value if shoulder else 0
        tower=-26 if shoulder else -12.5
        ring_item(prefix+'FixedBushing',fixed,(x,tower,z),8,5.1,6,'Custom bushing 8 OD / 5.1 ID x 6','bushing')
        ring_item(prefix+'HubBushing',moving,(0,-18.5 if shoulder else -5,0),8,5.1,12 if shoulder else 8,
                  'Custom hub bushing 8 OD / 5.1 ID','bushing')
        ring_item(prefix+'JournalBushing',fixed,(x,20 if shoulder else 17.5,z),14,12.1,6,
                  'Custom journal bushing 14 OD / 12.1 ID x 6','bushing')
        add(prefix+'PinClip',fixed,'clip',(x,tower+6.25,z),(),'5 mm DIN 471 retaining clip, 0.6 mm; clearance envelope')
        if not shoulder:
            ring_item(prefix+'JournalThrust',fixed,(x,17.1,z),18,12.2,.4,'Journal thrust shim 0.4 mm')
        # Pulley coupling: counterbored socket heads, washers, installed inserts.
        for i in range(4):
            a=i*math.pi/2; bx=10*math.cos(a); bz=10*math.sin(a)
            seat=-12 if shoulder else -.5
            add(prefix+'CouplingScrew'+str(i+1),moving,'screw',(bx,seat-.5,bz),(25 if shoulder else 18,),
                'M3 x '+str(25 if shoulder else 18)+' recessed socket screw')
            ring_item(prefix+'CouplingHeadWasher'+str(i+1),moving,(bx,seat-.5,bz),6,3.2,.5,'M3 small OD head washer')
            flange=9.5 if shoulder else 14
            ring_item(prefix+'CouplingInsert'+str(i+1),moving,(bx,flange,bz),4.3,3,3,
                      'M3 heat-set insert, installed envelope 4.3 OD x 3','insert')
            ring_item(prefix+'PulleyFlangeShim'+str(i+1),moving,(bx,flange-.5,bz),6,3.2,.5,'M3 pulley/flange shim')
            if not shoulder:
                ring_item(prefix+'PulleyHubSpacer'+str(i+1),moving,(bx,3,bz),6,3.4,1.5,'Pulley/hub spacer 1.5 mm','spacer',True)
        add(prefix+'MagnetGrub',moving,'grub',(3,33.75+encoders.OUTBOARD,0),(6,),'M3 x 6 magnet-insert grub screw',(1,0,0))
        ring_item(prefix+'MagnetBond',moving,(0,39+encoders.OUTBOARD,0),p.EncoderMagnetDiameter.Value+.3,
                  p.EncoderMagnetDiameter.Value,p.EncoderMagnetThickness.Value,'Magnet adhesive bond line','adhesive')
    # Motor cap nuts are captive in the saddle floor; external nuts cannot fit
    # in the 1 mm space between the saddle and its tensioning shelf.
    for joint,group in [('shoulder','GroundAssembly'),('elbow','UpperAssembly')]:
        prefix=joint.title(); elbow=joint=='elbow'
        x,z,face=(links.motor_x(p),-22,19.2) if elbow else (-p.ShoulderCenter.Value,p.ShoulderHeight.Value,14.7)
        offset=15 if elbow else 3; cy0=face+offset+6
        for i,dx in enumerate((-10.25,10.25),1):
            key=prefix+'Clamp'+str(i)
            add(key+'Screw',group,'screw',(x+dx,cy0,z+9),(20,),'M3 x 20 motor clamp screw',(0,0,-1))
            ring_item(key+'Washer',group,(x+dx,cy0,z+8.5),7,3.2,.5,'M3 clamp washer',axis=(0,0,1))
            add(key+'Nut',group,'nut',(x+dx,cy0,z-10),(),'M3 captive clamp nut',(0,0,1))
        row=30.5 if elbow else 14
        bottom=z-14 if elbow else z-16
        for i,dx in enumerate((-12,12),1):
            key=prefix+'Carriage'+str(i)
            add(key+'Screw',group,'screw',(x+dx,row,z-6.5),(12 if elbow else 14,),
                'M3 x '+str(12 if elbow else 14)+' carriage screw',(0,0,-1))
            ring_item(key+'TopWasher',group,(x+dx,row,z-7),7,3.2,.5,'M3 carriage washer',axis=(0,0,1))
            ring_item(key+'BottomWasher',group,(x+dx,row,bottom-.5),7,3.2,.5,'M3 carriage washer',axis=(0,0,1))
            add(key+'Nut',group,'nut',(x+dx,row,bottom-2.9),(),'M3 carriage nut',(0,0,1))
            ring_item(key+'Spacer',group,(x+dx,row,z-11),7,3.4,1,'Motor carriage spacer 1 mm','spacer',True,(0,0,1))
        pin_y=14.5 if elbow else 10
        add(prefix+'PinionGrub',group,'grub',(x+1,pin_y,z),(4,),'M3 x 4 pinion grub screw',(1,0,0))
    mx=p.UpperLength.Value-math.sqrt(C.center_for_belt(228)**2-22**2)
    for i,z in enumerate((-6,6),1):
        key='MotorCarrier'+str(i)
        through(key,'UpperAssembly',mx+15,z,-18.5,-3,20)
        ring_item(key+'Shim','UpperAssembly',(mx+15,-6.5,z),7,3.2,.5,'M3 carrier docking shim')
    return rows


def ensure(doc):
    """Idempotent migration used by both the builder and reattachment macro."""
    import arm_model
    rows=specifications(doc.Parameters)
    for name in ('ShoulderCouplingBolts','ElbowCouplingBolts'):
        if doc.getObject(name): doc.removeObject(name)
    for name,spec in rows.items():
        obj=doc.getObject(name)
        if obj is None:
            obj=doc.addObject('Part::FeaturePython',name)
            arm_model.Geometry(obj,'hardware',(name,),doc.Parameters)
            obj.addProperty('App::PropertyBool','Printable','Manufacturing')
            obj.addProperty('App::PropertyString','HardwareDescription','Manufacturing')
            doc.getObject(spec['group']).addObject(obj)
            obj.ViewObject.Proxy=0
        obj.Label=spec['label']+' | '+name
        obj.HardwareDescription=spec['label']
        obj.Printable=spec['printable']
        obj.ViewObject.ShapeColor=(.74,.76,.80)
        if spec['kind']=='bushing': obj.ViewObject.ShapeColor=(.28,.28,.30)
        elif spec['kind']=='insert': obj.ViewObject.ShapeColor=(.78,.61,.25)
        elif spec['kind']=='adhesive':
            obj.ViewObject.ShapeColor=(.85,.60,.22); obj.ViewObject.Transparency=65
        elif spec['printable']: obj.ViewObject.ShapeColor=(.25,.62,.56)
        obj.ViewObject.Visibility=True
        obj.touch()
    # Existing reference features now describe their actual installed stacks.
    doc.ShoulderLeftSpacer.FactoryArguments=repr((5,2.75,-19.05,.5,0,65))
    doc.ElbowLeftSpacer.FactoryArguments=repr((5,2.75,-5.6,.5,100,0))
    doc.ShoulderJournalSpacer.FactoryArguments=repr((9,6.1,12.6,7.4,0,65))
    for name in ('ShoulderLeftSpacer','ElbowLeftSpacer','ShoulderJournalSpacer'):
        doc.getObject(name).Printable=False
    for name in ('ShoulderAxle','ElbowAxle'):
        doc.getObject(name).Label=name+' | custom headed 5 mm pin with retaining groove'
    doc.recompute()
    return rows


def export_bom(doc,root):
    import json,os
    rows=specifications(doc.Parameters)
    installed=[dict(name=name,**spec) for name,spec in rows.items()]
    grouped={}
    for row in installed:
        key=(row['label'],tuple(row['size']),row['printable'])
        entry=grouped.setdefault(key,{'description':row['label'],'dimensions':row['size'],
                                      'printable':row['printable'],'quantity':0,'features':[]})
        entry['quantity']+=1;entry['features'].append(row['name'])
    extra=[
        {'description':'Custom shoulder pivot pin','quantity':1,'feature':'ShoulderAxle',
         'shaft_diameter_mm':5,'under_head_length_mm':55,'head_diameter_mm':10,'head_height_mm':3},
        {'description':'Custom elbow pivot pin','quantity':1,'feature':'ElbowAxle',
         'shaft_diameter_mm':5,'under_head_length_mm':39,'head_diameter_mm':10,'head_height_mm':3},
        {'description':'Pivot thrust washers','quantity':2,'OD_ID_thickness_mm':[10,5.5,.5]},
        {'description':'Shoulder journal thrust spacer','quantity':1,'OD_ID_length_mm':[18,12.2,7.4]},
        {'description':'GA12-N20 motor, actual gear ratio to be selected','quantity':2},
        {'description':'AS5600 PCB, provisional 23 mm square / 17 mm mounting pitch','quantity':2},
        {'description':'Diametrically magnetized magnet, provisional 6 diameter x 2.5 mm','quantity':2},
        {'description':'GT2 closed belt 160 mm pitch length x 6 mm width','quantity':1},
        {'description':'GT2 closed belt 228 mm pitch length x 6 mm width','quantity':1},
    ]
    report={'units':'mm','configuration':'Installed nominal geometry, not a supplier-qualified purchase list',
            'pin_groove':{'distance_from_under_head':6.2,'diameter':4.8,'width':.7},
            'hardware_groups':list(grouped.values()),'other_required_items':extra,'installed_features':installed,
            'omitted_geometry':['thread helices','insert knurls','circlip spring detail','wiring'],
            'external_interfaces':['base-to-table fasteners','tool attachment fasteners'],
            'sources':['https://www.accu.co.uk/external-circlips/73265-HEC-5-A2',
                       'https://www.westfieldfasteners.co.uk/Datasheets/ScrewBolt_SHCap_M.pdf']}
    with open(os.path.join(root,'output','hardware_bom.json'),'w') as stream:
        json.dump(report,stream,indent=2)
    return report
