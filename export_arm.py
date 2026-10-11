"""Export printable parts from the current FreeCAD model; orient and put on Z=0."""
import os, json
import FreeCAD as App
import MeshPart

def export_step(doc,root):
    """Bake rigid-group placements so STEP contains the installed assembly."""
    import Import
    from verification.checks import world_shape
    temporary=App.newDocument('ArmStepExport')
    try:
        items=[]
        for obj in doc.Objects:
            if not hasattr(obj,'Factory'): continue
            item=temporary.addObject('Part::Feature',obj.Name)
            item.Label=obj.Label
            item.Shape=world_shape(obj)
            if App.GuiUp: item.ViewObject.ShapeColor=obj.ViewObject.ShapeColor
            items.append(item)
        temporary.recompute()
        path=os.path.join(root,'output','2DOF_Belt_Arm.step')
        Import.export(items,path)
        return path
    finally:
        App.closeDocument(temporary.Name)
        App.setActiveDocument(doc.Name)

def export_print_parts(doc,root):
    folder=os.path.join(root,'output','stl')
    os.makedirs(folder,exist_ok=True)
    manifest_path=os.path.join(folder,'manifest.json')
    previous=json.load(open(manifest_path)) if os.path.exists(manifest_path) else []
    manifest=[]
    for obj in doc.Objects:
        if not getattr(obj,'Printable',False) or not hasattr(obj,'Shape'): continue
        for index,solid in enumerate(obj.Shape.Solids,1):
            shape=solid.copy()
            # Clamp caps/saddles and the base have horizontal print faces already.
            if obj.Factory=='hardware':
                from parts import hardware
                import ast
                spec=hardware.specifications(doc.Parameters)[ast.literal_eval(obj.FactoryArguments)[0]]
                rot=App.Rotation(App.Vector(*spec['axis']),App.Vector(0,0,1))
                shape=shape.transformGeometry(App.Placement(App.Vector(),rot).toMatrix())
            elif obj.Factory=='encoder_tray':
                # Flat rear face on the bed, PCB stand-offs pointing upward.
                shape.rotate(App.Vector(),App.Vector(1,0,0),-90)
            elif obj.Factory not in ('base','saddle','cap'):
                shape.rotate(App.Vector(),App.Vector(1,0,0),90)
            bounds=shape.BoundBox
            shape.translate(App.Vector(-bounds.XMin,-bounds.YMin,-bounds.ZMin))
            suffix='_'+str(index) if len(obj.Shape.Solids)>1 else ''
            name=obj.Name+suffix+'.stl'
            mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=0.08,AngularDeflection=0.2,Relative=False)
            mesh.translate(0,0,-mesh.BoundBox.ZMin)
            mesh.write(os.path.join(folder,name))
            manifest.append({'file':name,'source_feature':obj.Name,'triangles':mesh.CountFacets,
                'mesh_solid':mesh.isSolid(),'z_min_mm':mesh.BoundBox.ZMin,
                'thin_purchased_washer_recommended':obj.Name in ('ShoulderLeftSpacer','ElbowLeftSpacer')})
    # Remove only previously generated files superseded by this manifest, e.g.
    # purchased thrust washers that must no longer appear in the print set.
    current={entry['file'] for entry in manifest}
    for entry in previous:
        name=entry['file']
        if name not in current and os.path.basename(name)==name and name.endswith('.stl'):
            path=os.path.join(folder,name)
            if os.path.isfile(path): os.remove(path)
    with open(manifest_path,'w') as output:
        json.dump(manifest,output,indent=2)
    return manifest
