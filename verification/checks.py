import math
import itertools
import cad_config as C

def preflight():
    assert C.L1==100 and C.L2==90 and C.SHOULDER_Z==65
    assert C.SHOULDER_STACK['right_tower'][0]-C.SHOULDER_STACK['left_tower'][1]==40
    assert C.ELBOW_STACK['right_fork'][0]-C.ELBOW_STACK['left_fork'][1]==24
    for stack in (C.SHOULDER_STACK,C.ELBOW_STACK):
        ordered=sorted(stack.values())
        for a,b in zip(ordered,ordered[1:]):
            assert b[0]-a[1]>=-1e-8
    return {'shoulder_pitch_length':C.belt_length(C.SHOULDER_CENTER),'elbow_pitch_length':C.belt_length(C.ELBOW_CENTER),
        'GT2_160_center':C.center_for_belt(160),'GT2_228_center':C.center_for_belt(228)}

def world_shape(obj):
    s=obj.Shape.copy()
    s.Placement=obj.getGlobalPlacement()
    return s

def positive_bbox_overlap(a,b,tol=1e-7):
    """Touching bounding planes cannot contain a positive-volume collision."""
    return all(min(getattr(a,axis+'Max'),getattr(b,axis+'Max'))-
               max(getattr(a,axis+'Min'),getattr(b,axis+'Min'))>tol for axis in ('X','Y','Z'))

def assembly_contacts(doc):
    """Check load-bearing stack contacts, beyond absence of interference."""
    pairs=[]
    for prefix in ('Shoulder','Elbow'):
        support='BaseStand' if prefix=='Shoulder' else 'UpperArm'
        hub='UpperArm' if prefix=='Shoulder' else 'Forearm'
        shelf='BaseStand' if prefix=='Shoulder' else 'ProximalMotorBracket'
        pairs.extend([(prefix+'FixedBushing',support),(prefix+'JournalBushing',support),
                      (prefix+'HubBushing',hub),(prefix+'PinClip',prefix+'Axle'),
                      (prefix+'Cap',prefix+'MotorCan'),(prefix+'Saddle',prefix+'MotorCan')])
        for i in (1,2):
            key=prefix+'Tray'+str(i)
            pairs.extend([(prefix+'EncoderTray',key+'Spacer'),
                          (key+'Spacer',prefix+'EncoderMount'),
                          (prefix+'EncoderTray',key+'FrontWasher'),
                          (key+'BackWasher',prefix+'EncoderMount')])
            pairs.extend([(prefix+'Mount'+str(i)+'Shim',support),
                          (prefix+'Mount'+str(i)+'Shim',prefix+'EncoderMount'),
                          (prefix+'Carriage'+str(i)+'Spacer',prefix+'Saddle'),
                          (prefix+'Carriage'+str(i)+'Spacer',shelf)])
        for i in range(1,5):
            pairs.extend([(prefix+'EncoderBoard',prefix+'EncoderTray'),
                          (prefix+'PCB'+str(i)+'FrontWasher',prefix+'EncoderBoard'),
                          (prefix+'CouplingHeadWasher'+str(i),prefix+'CouplingScrew'+str(i)),
                          (prefix+'CouplingInsert'+str(i),prefix+'EncoderSleeve'),
                          (prefix+'PulleyFlangeShim'+str(i),prefix+'Pulley'),
                          (prefix+'PulleyFlangeShim'+str(i),prefix+'EncoderSleeve')])
            if prefix=='Elbow':
                pairs.extend([(prefix+'PulleyHubSpacer'+str(i),hub),
                              (prefix+'PulleyHubSpacer'+str(i),prefix+'Pulley')])
        pairs.extend([(prefix+'EncoderInsert',prefix+'EncoderSleeve'),
                      (prefix+'MagnetBond',prefix+'EncoderMagnet'),
                      (prefix+'MagnetBond',prefix+'EncoderInsert')])
    pairs.extend([('ShoulderCouplers','UpperArm'),('ShoulderCouplers','ShoulderPulley')])
    checks=[]
    for a,b in dict.fromkeys(pairs):
        distance=doc.getObject(a).Shape.distToShape(doc.getObject(b).Shape)[0]
        checks.append({'a':a,'b':b,'distance_mm':round(distance,8),'contact':distance<1e-5})
    joints={}
    for name in ('ShoulderRevolute','ElbowRevolute'):
        j=doc.getObject(name)
        joints[name]=bool(j.Reference1 and j.Reference2)
    return {'contacts':checks,'all_required_contacts_present':all(c['contact'] for c in checks),
            'native_revolute_references_populated':joints,
            'rigid_groups':['GroundAssembly','UpperAssembly','ForearmAssembly'],
            'magnetic_air_gaps_mm':{prefix:getattr(doc.Parameters,prefix+'EncoderGap').Value for prefix in ('Shoulder','Elbow')}}

def validate(doc,objects,changed_names=None):
    invalid=[]; intersections=[]
    shapes={o.Name:world_shape(o) for o in objects}
    for o in objects:
        if o.Shape.isNull() or not o.Shape.isValid(): invalid.append(o.Name)
    for a,b in itertools.combinations(objects,2):
        if changed_names is not None and a.Name not in changed_names and b.Name not in changed_names: continue
        sa,sb=shapes[a.Name],shapes[b.Name]
        if not positive_bbox_overlap(sa.BoundBox,sb.BoundBox): continue
        v=sa.common(sb).Volume
        if v>0.0001: intersections.append({'a':a.Name,'b':b.Name,'volume_mm3':round(v,6)})
    return {'invalid_shapes':invalid,'intersections':intersections,'solid_objects':len(objects),
        'single_solid_parts_valid':all(len(o.Shape.Solids)==1 for o in objects if o.Factory not in ('coupling','boltset')),
        'intentional_compounds':[o.Name for o in objects if o.Factory in ('coupling','boltset')]}

def sampled_motion(doc,objects,changed_names=None,shoulder_samples=None):
    import FreeCAD as App
    from parts.common import V,Y
    p=doc.Parameters
    groups={o.Name:next(g.Name for g in o.InList if g.TypeId=='App::Part') for o in objects}
    failures=[]; count=0; relative_cache={}
    shoulder_samples=shoulder_samples or (0,11.25,22.5,35,45,67.5,90)
    for shoulder in shoulder_samples:
        for elbow in (-90,-45,0,45,90):
            theta=math.radians(shoulder)
            placements={
                'GroundAssembly':App.Placement(),
                'UpperAssembly':App.Placement(V(0,0,p.ShoulderHeight.Value),App.Rotation(Y,-shoulder)),
                'ForearmAssembly':App.Placement(V(p.UpperLength.Value*math.cos(theta),0,p.ShoulderHeight.Value+p.UpperLength.Value*math.sin(theta)),App.Rotation(Y,-shoulder-elbow))}
            shapes={}
            for o in objects:
                s=o.Shape.copy(); s.Placement=placements[groups[o.Name]]
                shapes[o.Name]=s
            for a,b in itertools.combinations(objects,2):
                if changed_names is not None and a.Name not in changed_names and b.Name not in changed_names: continue
                if groups[a.Name]==groups[b.Name]: continue
                pair_groups={groups[a.Name],groups[b.Name]}
                if pair_groups=={'GroundAssembly','UpperAssembly'}: signature=(shoulder,)
                elif pair_groups=={'UpperAssembly','ForearmAssembly'}: signature=(elbow,)
                else: signature=(shoulder,elbow)
                cache_key=(a.Name,b.Name,signature)
                if cache_key in relative_cache:
                    vol=relative_cache[cache_key]
                    if vol>0.0001:
                        failures.append({'shoulder_deg':shoulder,'elbow_deg':elbow,'a':a.Name,'b':b.Name,'volume_mm3':round(vol,6)})
                    continue
                sa,sb=shapes[a.Name],shapes[b.Name]
                if not positive_bbox_overlap(sa.BoundBox,sb.BoundBox):
                    relative_cache[cache_key]=0
                    continue
                vol=sa.common(sb).Volume
                relative_cache[cache_key]=vol
                if vol>0.0001:
                    failures.append({'shoulder_deg':shoulder,'elbow_deg':elbow,'a':a.Name,'b':b.Name,'volume_mm3':round(vol,6)})
            count+=1
    return {'sampled_poses':count,'shoulder_samples':list(shoulder_samples),'elbow_samples':[-90,-45,0,45,90],
            'intersections':failures,'continuous_sweep_proven':False}
