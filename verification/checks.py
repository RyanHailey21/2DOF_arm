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
            assert b[0]-a[1]>=0.5
    return {'shoulder_pitch_length':C.belt_length(C.SHOULDER_CENTER),'elbow_pitch_length':C.belt_length(C.ELBOW_CENTER),
        'GT2_160_center':C.center_for_belt(160),'GT2_228_center':C.center_for_belt(228)}

def world_shape(obj):
    s=obj.Shape.copy()
    s.Placement=obj.getGlobalPlacement()
    return s

def validate(doc,objects):
    invalid=[]; intersections=[]
    shapes={o.Name:world_shape(o) for o in objects}
    for o in objects:
        if o.Shape.isNull() or not o.Shape.isValid(): invalid.append(o.Name)
    for a,b in itertools.combinations(objects,2):
        sa,sb=shapes[a.Name],shapes[b.Name]
        if not sa.BoundBox.intersect(sb.BoundBox): continue
        v=sa.common(sb).Volume
        if v>0.0001: intersections.append({'a':a.Name,'b':b.Name,'volume_mm3':round(v,6)})
    return {'invalid_shapes':invalid,'intersections':intersections,'solid_objects':len(objects),
        'single_solid_parts_valid':all(len(o.Shape.Solids)==1 for o in objects if o.Factory not in ('coupling','boltset')),
        'intentional_compounds':[o.Name for o in objects if o.Factory in ('coupling','boltset')]}

def sampled_motion(doc,objects):
    import FreeCAD as App
    from parts.common import V,Y
    p=doc.Parameters
    groups={o.Name:next(g.Name for g in o.InList if g.TypeId=='App::Part') for o in objects}
    failures=[]; count=0; relative_cache={}
    shoulder_samples=(0,11.25,22.5,35,45,67.5,90)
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
                if not sa.BoundBox.intersect(sb.BoundBox):
                    relative_cache[cache_key]=0
                    continue
                vol=sa.common(sb).Volume
                relative_cache[cache_key]=vol
                if vol>0.0001:
                    failures.append({'shoulder_deg':shoulder,'elbow_deg':elbow,'a':a.Name,'b':b.Name,'volume_mm3':round(vol,6)})
            count+=1
    return {'sampled_poses':count,'shoulder_samples':list(shoulder_samples),'elbow_samples':[-90,-45,0,45,90],
            'intersections':failures,'continuous_sweep_proven':False}
