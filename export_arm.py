"""Export printable parts from the current FreeCAD model; orient and put on Z=0."""
import os, json
import FreeCAD as App
import MeshPart

def export_print_parts(doc,root):
    folder=os.path.join(root,'output','stl')
    os.makedirs(folder,exist_ok=True)
    manifest=[]
    for obj in doc.Objects:
        if not getattr(obj,'Printable',False) or not hasattr(obj,'Shape'): continue
        for index,solid in enumerate(obj.Shape.Solids,1):
            shape=solid.copy()
            # Clamp caps/saddles and the base have horizontal print faces already.
            if obj.Factory=='encoder_tray':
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
    with open(os.path.join(folder,'manifest.json'),'w') as output:
        json.dump(manifest,output,indent=2)
    return manifest
