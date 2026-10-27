import adsk.core, adsk.fusion, traceback

OUT = r'C:\Altium\Practica_Fusion\carcasa_resultado.txt'
IMG = r'C:\Altium\Practica_Fusion'

def mm(v):
    return v / 10.0

def run(context):
    app = adsk.core.Application.get()
    log = []
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        for o in list(root.occurrences):
            if o.component.name == 'Carcasa':
                o.deleteMe()

        # medidas (mm) tomadas de la placa
        BX0, BY0, BX1, BY1 = 0.0, 0.0, 68.6, 53.35
        HOLG, PARED, PISO = 1.0, 2.0, 2.0
        ZFONDO, ZTOPE, ZTAPA = -3.0, 13.0, 2.0
        ox0, oy0 = BX0 - HOLG - PARED, BY0 - HOLG - PARED
        ox1, oy1 = BX1 + HOLG + PARED, BY1 + HOLG + PARED
        ix0, iy0 = BX0 - HOLG, BY0 - HOLG
        ix1, iy1 = BX1 + HOLG, BY1 + HOLG
        log.append('Placa: %.2f x %.2f mm' % (BX1 - BX0, BY1 - BY0))
        log.append('Cavidad: %.2f x %.2f mm, alto util %.1f mm (z %.1f a %.1f)' % (ix1 - ix0, iy1 - iy0, ZTOPE - ZFONDO, ZFONDO, ZTOPE))
        log.append('Exterior: %.2f x %.2f mm' % (ox1 - ox0, oy1 - oy0))

        occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
        comp = occ.component
        comp.name = 'Carcasa'
        xy = comp.xYConstructionPlane
        P3 = adsk.core.Point3D.create
        VI = adsk.core.ValueInput.createByReal

        def rect(x0, y0, x1, y1):
            sk = comp.sketches.add(xy)
            sk.sketchCurves.sketchLines.addTwoPointRectangle(P3(mm(x0), mm(y0), 0), P3(mm(x1), mm(y1), 0))
            return sk

        def extr(profiles, z0, z1, op, target=None):
            ei = comp.features.extrudeFeatures.createInput(profiles, op)
            ei.startExtent = adsk.fusion.OffsetStartDefinition.create(VI(mm(z0)))
            ei.setDistanceExtent(False, VI(mm(z1 - z0)))
            if target is not None:
                ei.participantBodies = [target]
            return comp.features.extrudeFeatures.add(ei)

        # base: bloque exterior y vaciado
        sk = rect(ox0, oy0, ox1, oy1)
        f = extr(sk.profiles.item(0), ZFONDO - PISO, ZTOPE, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        base = f.bodies.item(0)
        base.name = 'Carcasa_base'
        sk = rect(ix0, iy0, ix1, iy1)
        extr(sk.profiles.item(0), ZFONDO, ZTOPE + 1.0, adsk.fusion.FeatureOperations.CutFeatureOperation, base)

        # 4 soportes bajo la placa (dejan 0,2 mm de holgura bajo el cobre)
        sk = comp.sketches.add(xy)
        for (x, y) in ((12.0, 8.0), (56.0, 8.0), (12.0, 45.0), (56.0, 45.0)):
            sk.sketchCurves.sketchCircles.addByCenterRadius(P3(mm(x), mm(y), 0), mm(2.5))
        profs = adsk.core.ObjectCollection.create()
        for i in range(sk.profiles.count):
            profs.add(sk.profiles.item(i))
        extr(profs, ZFONDO - 0.5, -0.2, adsk.fusion.FeatureOperations.JoinFeatureOperation, base)

        # tapa
        sk = rect(ox0, oy0, ox1, oy1)
        f = extr(sk.profiles.item(0), ZTOPE, ZTOPE + ZTAPA, adsk.fusion.FeatureOperations.NewBodyFeatureOperation)
        tapa = f.bodies.item(0)
        tapa.name = 'Carcasa_tapa'
        log.append('Carcasa creada: base (con 4 soportes) y tapa')
        base_p = occ.bRepBodies.itemByName('Carcasa_base')
        tapa_p = occ.bRepBodies.itemByName('Carcasa_tapa')

        # prueba de interferencia (paso 23)
        col = adsk.core.ObjectCollection.create()
        nombres = []
        for o in root.allOccurrences:
            for b in o.bRepBodies:
                col.add(b)
                nombres.append('%s/%s' % (o.name, b.name))
        log.append('Cuerpos analizados: %d' % col.count)
        inp = design.createInterferenceInput(col)
        inp.areCoincidentFacesIncluded = False
        res = design.analyzeInterference(inp)
        log.append('Interferencias totales encontradas: %d' % res.count)
        con_carcasa = 0
        for i in range(res.count):
            r = res.item(i)
            a = '%s/%s' % (r.entityOne.assemblyContext.name if r.entityOne.assemblyContext else '', r.entityOne.name)
            b = '%s/%s' % (r.entityTwo.assemblyContext.name if r.entityTwo.assemblyContext else '', r.entityTwo.name)
            es = ('Carcasa' in a) or ('Carcasa' in b)
            if es:
                con_carcasa += 1
            log.append('  %s <-> %s  vol=%.6f cm3  %s' % (a, b, r.interferenceBody.volume, '[CON CARCASA]' if es else '[dentro de la placa]'))
        log.append('Interferencias que involucran la carcasa: %d' % con_carcasa)

        # distancias minimas (holguras)
        mm_ = app.measureManager
        piezas = {}
        for o in root.allOccurrences:
            for b in o.bRepBodies:
                piezas['%s/%s' % (o.name, b.name)] = b
        def dist(a, b):
            return mm_.measureMinimumDistance(a, b).value * 10.0
        for k, b in piezas.items():
            if 'Carcasa_tapa' in k or 'Carcasa_base' in k:
                continue
            if 'copper' in k or 'overlay' in k:
                continue
            log.append('Holgura tapa -> %s: %.2f mm' % (k, dist(tapa_p, b)))
            log.append('Holgura base -> %s: %.2f mm' % (k, dist(base_p, b)))
        log.append('Holgura tapa -> base (altura interior): %.2f mm' % (dist(tapa_p, base_p)))

        # imagenes
        vp = app.activeViewport
        cam = vp.camera
        cam.viewOrientation = adsk.core.ViewOrientations.IsoTopRightViewOrientation
        vp.camera = cam
        vp.fit()
        tapa_p.isLightBulbOn = False
        adsk.doEvents()
        vp.saveAsImageFile(IMG + r'\carcasa_sin_tapa.png', 1600, 1000)
        tapa_p.isLightBulbOn = True
        adsk.doEvents()
        vp.saveAsImageFile(IMG + r'\carcasa_con_tapa.png', 1600, 1000)
        log.append('imagenes guardadas')
    except:
        log.append(traceback.format_exc())
    open(OUT, 'w').write('\n'.join(log))
