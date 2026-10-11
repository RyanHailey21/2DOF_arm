"""Run only inside FreeCAD, via the MCP execute_code tool or BuildArm.FCMacro."""
import os, json, math
import FreeCAD as App
import FreeCADGui as Gui
import Part
import cad_config as C
import arm_model
from parts.common import V,Y
from verification.checks import preflight,validate

ROOT=os.path.dirname(os.path.abspath(__file__))

def build():
    budgets=preflight()
    doc=App.newDocument('BeltArm2DOF')
    doc.Label='2-DOF GT2 arm - drawing-based N20'
    p=doc.addObject('App::FeaturePython','Parameters')
    p.Label='Design parameters / pose (degrees)'
    for name,value in [('UpperLength',100),('ForearmLength',90),('ShoulderHeight',65),
        ('ShoulderCenter',C.center_for_belt(160)),('ElbowCenter',C.center_for_belt(228)),('TensionTravel',4),('PivotBore',5.5)]:
        p.addProperty('App::PropertyLength',name,'Dimensions'); setattr(p,name,value)
    for name,value in [('ShoulderAngle',35),('ElbowAngle',-20)]:
        p.addProperty('App::PropertyAngle',name,'Pose'); setattr(p,name,value)
    p.addProperty('App::PropertyString','MotorDrawing','Source').MotorDrawing='GA12-N20_Motor_Datasheet.pdf, page 2: 9 mm gearbox + 15 mm can'
    p.addProperty('App::PropertyString','ModelNotes','Source').ModelNotes='Nominal GT2 grooves; smooth belt envelopes; drawing overrides README motor dimensions. Run BuildArm.FCMacro before parameter edits.'
    arm_model.Parameters(p)
    arm_model.encoders.ensure_parameters(p)
    assembly=doc.addObject('Assembly::AssemblyObject','ArmAssembly')
    assembly.Label='Belt arm | 2 revolute joints'
    ground=doc.addObject('App::Part','GroundAssembly'); ground.Label='Ground | base and shoulder drive'
    upper=doc.addObject('App::Part','UpperAssembly'); upper.Label='Link 1 | 100 mm and elbow drive'
    fore=doc.addObject('App::Part','ForearmAssembly'); fore.Label='Link 2 | 90 mm and tool flange'
    for group in (ground,upper,fore): assembly.addObject(group)
    objects=[]; printable=[]
    blue=(0.12,0.35,0.56); orange=(0.94,0.42,0.10); dark=(0.16,0.19,0.22)
    def feature(group,name,label,kind,args=(),color=blue,printable_part=True):
        o=doc.addObject('Part::FeaturePython',name); o.Label=label
        arm_model.Geometry(o,kind,args,p)
        o.addProperty('App::PropertyBool','Printable','Manufacturing').Printable=printable_part
        group.addObject(o); o.ViewObject.Proxy=0; o.ViewObject.ShapeColor=color
        o.ViewObject.Visibility=True
        o.ViewObject.LineColor=(0.10,0.12,0.14)
        o.ViewObject.Deviation=0.1
        objects.append(o)
        if printable_part: printable.append(o)
        return o
    b=feature(ground,'BaseStand','Base | 40 mm tower span / M5 mounting','base')
    u=feature(upper,'UpperArm','Upper arm | 100 mm / 24 mm clevis','upper')
    f=feature(fore,'Forearm','Forearm | 90 mm / 26 mm flange','forearm',color=orange)
    feature(upper,'ProximalMotorBracket','Elbow motor | removable proximal carrier / M3','bracket')
    for joint,group in [('shoulder',ground),('elbow',upper)]:
        prefix=joint.title()
        feature(group,prefix+'Saddle',prefix+' motor saddle | sliding +/-4 mm','saddle',(joint,))
        feature(group,prefix+'Cap',prefix+' removable M3 clamp cap','cap',(joint,),color=dark)
        feature(group,prefix+'Gearbox',prefix+' N20 gearbox | 12 x 10 x 9','gearbox',(joint,),color=(0.73,0.62,0.28),printable_part=False)
        feature(group,prefix+'MotorCan',prefix+' motor | 15 mm flattened can','can',(joint,),color=(0.70,0.72,0.74),printable_part=False)
        feature(group,prefix+'MotorShaft',prefix+' motor | 3 mm D-shaft','shaft',(joint,),color=(0.81,0.82,0.84),printable_part=False)
        feature(group,prefix+'Pinion',prefix+' 16T GT2 | D-bore / M3 grub screw','pulley',(joint,True),color=dark)
        feature(group,prefix+'Belt',prefix+' 6 mm GT2 belt envelope','belt',(joint,),color=(0.08,0.09,0.10),printable_part=False)
    feature(upper,'ShoulderPulley','Shoulder 48T GT2 | 20 mm M3 PCD','pulley',('shoulder',False),color=orange)
    feature(fore,'ElbowPulley','Elbow 48T GT2 | 20 mm M3 PCD','pulley',('elbow',False),color=orange)
    feature(ground,'ShoulderAxle','Shoulder M5 shaft | 58 mm','axle',(2.5,-29,58,0,65),color=(0.8,0.8,0.82),printable_part=False)
    feature(upper,'ElbowAxle','Elbow M5 shaft | 42 mm','axle',(2.5,-15.5,42,100,0),color=(0.8,0.8,0.82),printable_part=False)
    for group,name,interval,x in [(ground,'ShoulderLeft',(-19.5,-19),0),
        (upper,'ElbowLeft',(-6,-5.5),100)]:
        z=65 if group==ground else 0
        feature(group,name+'Spacer',name+' M5 spacer','ring',(5,2.75,interval[0],interval[1]-interval[0],x,z),color=dark)
    # Larger journal spacers clear the rotating 12 mm OD magnet sleeve.
    feature(ground,'ShoulderJournalSpacer','Shoulder | outboard sleeve spacer','ring',(9,6.15,13,6.5,0,65),color=dark)
    feature(upper,'ShoulderCouplers','Shoulder pulley | four stand-off spacers','coupling',color=dark)
    feature(upper,'ShoulderCouplingBolts','Shoulder | 4 x M3 coupling shanks','boltset',(-19,32,0,0),color=(0.8,0.8,0.82),printable_part=False)
    feature(fore,'ElbowCouplingBolts','Elbow | 4 x M3 coupling shanks','boltset',(-5.5,23,0,0),color=(0.8,0.8,0.82),printable_part=False)
    for joint,fixed,moving in [('shoulder',ground,upper),('elbow',upper,fore)]:
        for kind in ('mount','tray','board','sleeve','insert','magnet'):
            group=moving if kind in ('sleeve','insert','magnet') else fixed
            feature(group,joint.title()+'Encoder'+kind.title(),joint.title()+' AS5600 | '+kind,
                'encoder_'+kind,(joint,),color=(0.25,0.62,0.56) if kind not in ('board','magnet') else (0.82,0.83,0.77),
                printable_part=kind not in ('board','magnet'))
    doc.recompute()
    arm_model.pose(doc)
    import JointObject
    joints=assembly.newObject('Assembly::JointGroup','Joints')
    g=joints.newObject('App::FeaturePython','GroundedBase')
    JointObject.GroundedJoint(g,ground)
    JointObject.ViewProviderGroundedJoint(g.ViewObject)
    arm_model.ensure_joint_view_providers(doc)
    for name,pa,pb,oa,ob,x,z in [('ShoulderRevolute',ground,upper,b,u,0,65),('ElbowRevolute',upper,fore,u,f,100,0)]:
        j=joints.newObject('App::FeaturePython',name)
        JointObject.Joint(j,1)
        JointObject.ViewProviderJoint(j.ViewObject)
        arm_model.ensure_joint_view_providers(doc)
        ea=arm_model.circular_edge(oa,x,z,4)
        eb=arm_model.circular_edge(ob,0,0,4)
        suba=oa.Name+'.'+ea; subb=ob.Name+'.'+eb
        j.Reference1=(pa,[suba,suba]); j.Reference2=(pb,[subb,subb])
        j.Detach1=True; j.Detach2=True
        j.Placement1=App.Placement(V(x,0,z),App.Rotation(V(0,0,1),Y))
        j.Placement2=App.Placement(V(0,0,0),App.Rotation(V(0,0,1),Y))
        j.Label=name.replace('Revolute',' | revolute about Y')
        j.ViewObject.Visibility=False
    arm_model.hardware.ensure(doc)
    objects=[o for o in doc.Objects if hasattr(o,'Factory')]
    printable=[o for o in objects if o.Printable]
    doc.recompute()
    arm_model.pose(doc)
    for o in objects: o.ViewObject.Visibility=True
    for group in (assembly,ground,upper,fore): group.ViewObject.Visibility=True
    Gui.activeDocument().activeView().viewAxonometric(); Gui.activeDocument().activeView().fitAll()
    os.makedirs(os.path.join(ROOT,'output'),exist_ok=True)
    path=os.path.join(ROOT,'output','2DOF_Belt_Arm.FCStd')
    doc.saveAs(path)
    print('Built '+path)
    print('Preflight: '+json.dumps(budgets))
    return doc,objects,printable

if __name__=='__main__':
    doc,objects,printable=build()
