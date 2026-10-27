import adsk.core, adsk.fusion, traceback
IMG = r'C:\Altium\Practica_Fusion'

def run(context):
    app = adsk.core.Application.get()
    log = []
    try:
        design = adsk.fusion.Design.cast(app.activeProduct)
        root = design.rootComponent
        carc = None
        for o in root.occurrences:
            if o.component.name == 'Carcasa':
                carc = o
        tapa = carc.bRepBodies.itemByName('Carcasa_tapa')
        base = carc.bRepBodies.itemByName('Carcasa_base')
        vp = app.activeViewport

        def vista(eye, tgt, up, ext, nombre, tapa_visible=True):
            tapa.isLightBulbOn = tapa_visible
            cam = vp.camera
            cam.isSmoothTransition = False
            cam.cameraType = adsk.core.CameraTypes.OrthographicCameraType
            cam.target = adsk.core.Point3D.create(*tgt)
            cam.eye = adsk.core.Point3D.create(*eye)
            cam.upVector = adsk.core.Vector3D.create(*up)
            cam.setExtents(ext, ext * 0.65)
            vp.camera = cam
            adsk.doEvents()
            vp.refresh()
            vp.saveAsImageFile(IMG + '\\' + nombre, 1600, 1000)
            log.append('guardada ' + nombre)

        c = (3.43, 2.67, 0.3)
        # isometrica, tapa oculta (se ve la placa dentro de la base)
        vista((c[0] + 14, c[1] - 14, c[2] + 12), c, (0, 0, 1), 11.0, 'carcasa_iso_sin_tapa.png', False)
        # isometrica con tapa
        vista((c[0] + 14, c[1] - 14, c[2] + 12), c, (0, 0, 1), 11.0, 'carcasa_iso_con_tapa.png', True)
        # superior sin tapa
        vista((c[0], c[1], c[2] + 30), c, (0, 1, 0), 9.0, 'carcasa_superior_sin_tapa.png', False)
        # lateral (seccion visual: frontal con tapa oculta)
        vista((c[0], c[1] - 30, c[2]), c, (0, 0, 1), 9.0, 'carcasa_frontal.png', True)
        tapa.isLightBulbOn = True
    except:
        log.append(traceback.format_exc())
    open(IMG + r'\vistas_resultado.txt', 'w').write('\n'.join(log))
