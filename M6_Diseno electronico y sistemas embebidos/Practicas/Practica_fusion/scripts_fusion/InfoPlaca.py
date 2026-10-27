import adsk.core, adsk.fusion, traceback

def run(context):
    app = adsk.core.Application.get()
    ui = app.userInterface
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        L = []
        L.append('doc=' + app.activeDocument.name)
        bb = root.boundingBox
        L.append('root bbox cm: %.4f %.4f %.4f  ->  %.4f %.4f %.4f' % (bb.minPoint.x, bb.minPoint.y, bb.minPoint.z, bb.maxPoint.x, bb.maxPoint.y, bb.maxPoint.z))
        for occ in root.allOccurrences:
            b = occ.boundingBox
            L.append('%s | %.4f %.4f %.4f -> %.4f %.4f %.4f' % (occ.name, b.minPoint.x, b.minPoint.y, b.minPoint.z, b.maxPoint.x, b.maxPoint.y, b.maxPoint.z))
        L.append('bodies root=%d' % root.bRepBodies.count)
        L.append('upAxis=' + str(design.rootComponent.yConstructionAxis.geometry.direction.asArray()))
        open(r'C:\Altium\Practica_Fusion\info_fusion.txt','w').write('\n'.join(L))
    except:
        open(r'C:\Altium\Practica_Fusion\info_fusion.txt','w').write(traceback.format_exc())
