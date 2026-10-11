"""Parametric FreeCAD features. Load BuildArm.FCMacro before editing a saved model."""
import FreeCAD as App
from parts import base, links, motors, transmission, encoders, hardware
from parts.common import *

class Parameters:
    def __init__(self,obj):
        obj.Proxy=self
    def execute(self,obj):
        pass
    def onChanged(self,obj,prop):
        if prop in ('ShoulderAngle','ElbowAngle','UpperLength','ShoulderHeight'):
            pose(obj.Document)

class Geometry:
    def __init__(self,obj,kind,args,settings):
        obj.addProperty('App::PropertyLinkGlobal','Parameters','Design').Parameters=settings
        obj.addProperty('App::PropertyString','Factory','Design').Factory=kind
        obj.addProperty('App::PropertyString','FactoryArguments','Design').FactoryArguments=repr(args)
        obj.setEditorMode('Factory',1)
        obj.setEditorMode('FactoryArguments',1)
        obj.Proxy=self
    def execute(self,obj):
        import ast
        p=obj.Parameters
        a=ast.literal_eval(obj.FactoryArguments)
        if obj.Factory=='hardware': s=hardware.shape(hardware.specifications(p)[a[0]])
        elif obj.Factory=='base': s=base.stand(p)
        elif obj.Factory=='upper': s=links.upper(p)
        elif obj.Factory=='bracket': s=links.proximal_motor_bracket(p)
        elif obj.Factory=='forearm': s=links.forearm(p)
        elif obj.Factory.startswith('encoder_'):
            joint=a[0]
            kind=obj.Factory[8:]
            if kind=='sleeve': s=encoders.sleeve(joint)
            elif kind=='insert': s=encoders.insert(p)
            elif kind=='magnet': s=encoders.magnet(p)
            elif kind=='mount': s=encoders.mount(p,joint)
            elif kind=='tray': s=encoders.tray(p,joint)
            elif kind=='board': s=encoders.board(p,joint)
            else: raise ValueError(kind)
            s=encoders.local_shift(s,p,joint,kind in ('sleeve','insert','magnet'),kind in ('tray','board'))
        elif obj.Factory in ('gearbox','can','shaft','saddle','cap'):
            elbow=a[0]=='elbow'
            x,z,face=(links.motor_x(p),-22.,19.2) if elbow else (-p.ShoulderCenter.Value,p.ShoulderHeight.Value,14.7)
            f={'gearbox':motors.gearbox,'can':motors.motor_can,'shaft':motors.shaft,
               'saddle':lambda x,z,f:motors.saddle(x,z,f,False,15 if elbow else 3),
               'cap':lambda x,z,f:motors.saddle(x,z,f,True,15 if elbow else 3)}[obj.Factory]
            s=f(x,z,face)
        elif obj.Factory=='pulley':
            joint,pinion=a
            if joint=='shoulder':
                x,z=( -p.ShoulderCenter.Value,p.ShoulderHeight.Value) if pinion else (0,0)
                y=0.
            else:
                x,z=(links.motor_x(p),-22.) if pinion else (0,0)
                y=4.5
            s=transmission.pulley(16 if pinion else 48,y,x,z,pinion,p.PivotBore.Value)
        elif obj.Factory=='belt':
            if a[0]=='shoulder':
                s=transmission.belt((-p.ShoulderCenter.Value,p.ShoulderHeight.Value),(0,p.ShoulderHeight.Value),1.5)
            else:
                s=transmission.belt((links.motor_x(p),-22.),(p.UpperLength.Value,0),6.)
        elif obj.Factory=='ring':
            a=list(a)
            if obj.Name.startswith('Elbow'): a[4]=p.UpperLength.Value
            if obj.Name.startswith('Shoulder'): a[5]=p.ShoulderHeight.Value
            s=ring(*a)
        elif obj.Factory=='axle':
            a=list(a)
            if obj.Name.startswith('Elbow'): a[3]=p.UpperLength.Value
            if obj.Name.startswith('Shoulder'): a[4]=p.ShoulderHeight.Value
            # Headed custom pivot pin, retained immediately inside the fixed
            # support by a groove clip. The far end remains clear of the magnet.
            r,y,h,x,z=a
            front=-26 if obj.Name.startswith('Shoulder') else -12.5
            end=29 if obj.Name.startswith('Shoulder') else 26.5
            s=fuse([cy(2.5,front,end-front,x,z),cy(5,front-3,3,x,z)])
            s=s.cut(ring(2.6,2.4,front+6.2,.7,x,z))
        elif obj.Factory=='coupling':
            s=Part.makeCompound([ring(2.5,1.7,-6.5,6.5,10*math.cos(i*math.pi/2),10*math.sin(i*math.pi/2)) for i in range(4)])
        elif obj.Factory=='boltset':
            y,h,x,z=a
            s=Part.makeCompound([cy(1.5,y,h,x+10*math.cos(i*math.pi/2),z+10*math.sin(i*math.pi/2)) for i in range(4)])
        else: raise ValueError(obj.Factory)
        obj.Shape=s

def pose(doc):
    p=doc.getObject('Parameters')
    u=doc.getObject('UpperAssembly'); f=doc.getObject('ForearmAssembly')
    if not p or not u or not f: return
    t=p.ShoulderAngle.Value; e=p.ElbowAngle.Value
    u.Placement=App.Placement(V(0,0,p.ShoulderHeight.Value),App.Rotation(Y,-t))
    rad=math.radians(t)
    f.Placement=App.Placement(V(p.UpperLength.Value*math.cos(rad),0,p.ShoulderHeight.Value+p.UpperLength.Value*math.sin(rad)),App.Rotation(Y,-t-e))

def circular_edge(obj,x,z,r):
    for i,edge in enumerate(obj.Shape.Edges,1):
        c=edge.Curve
        if isinstance(c,Part.Circle) and abs(c.Radius-r)<1e-5 and abs(c.Center.x-x)<1e-5 and abs(c.Center.z-z)<1e-5:
            return 'Edge'+str(i)
    raise ValueError('No matching circular edge in '+obj.Name)

def ensure_joint_view_providers(doc):
    """Repair legacy joints created without Assembly's GUI providers."""
    import JointObject
    for name,provider in (
        ('GroundedBase',JointObject.ViewProviderGroundedJoint),
        ('ShoulderRevolute',JointObject.ViewProviderJoint),
        ('ElbowRevolute',JointObject.ViewProviderJoint)):
        obj=doc.getObject(name)
        if obj and not isinstance(obj.ViewObject.Proxy,provider):
            visible=obj.ViewObject.Visibility
            provider(obj.ViewObject)
            obj.ViewObject.Visibility=visible
        if obj and not hasattr(obj.ViewObject.Proxy,'app_obj'):
            obj.ViewObject.Proxy.attach(obj.ViewObject)

def refresh_joint_references(doc):
    ensure_joint_view_providers(doc)
    p=doc.Parameters
    for name,pa,pb,oa,ob,x,z in [
        ('ShoulderRevolute',doc.GroundAssembly,doc.UpperAssembly,doc.BaseStand,doc.UpperArm,0,p.ShoulderHeight.Value),
        ('ElbowRevolute',doc.UpperAssembly,doc.ForearmAssembly,doc.UpperArm,doc.Forearm,p.UpperLength.Value,0)]:
        j=doc.getObject(name)
        if not j: continue
        ea=circular_edge(oa,x,z,4)
        eb=circular_edge(ob,0,0,4)
        sa=oa.Name+'.'+ea; sb=ob.Name+'.'+eb
        j.Reference1=(pa,[sa,sa]); j.Reference2=(pb,[sb,sb])
        j.Detach1=True; j.Detach2=True
        j.Placement1=App.Placement(V(x,0,z),App.Rotation(Z,Y))
        j.Placement2=App.Placement(V(),App.Rotation(Z,Y))
