"""La rueda de la portada: la C del logotipo en 3D, la pista clara y la bola.
Uso: python scripts/dibujos/anillo.py 900 72
"""
import math, sys, time
from base import *
import bpy, numpy as np
from PIL import Image, ImageFilter
# Geometría del logotipo: radio 23, grosor 11, abertura de ±44,1° a la derecha
R, r = 2.3, .55
MEDIA = math.asin(16/23)
ESC = 7.6          # unidades que abarca la imagen del anillo
BOLA = 4.2         # unidades que abarca la imagen de la bola
RES = int(sys.argv[1]); MU = int(sys.argv[2]); CUALES = sys.argv[3].split(',') if len(sys.argv) > 3 else ['color', 'blanco', 'bola']

def anillo(radio=r):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = radio; c.bevel_resolution = 20; c.use_fill_caps = True
    N = 300; s = c.splines.new('POLY'); s.points.add(N)
    for i in range(N+1):
        a = MEDIA + (2*math.pi - 2*MEDIA)*i/N; s.points[i].co = (R*math.cos(a), R*math.sin(a), 0, 1)
    o = bpy.data.objects.new('anillo', c); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = suave(bpy.context.object); piezas = [o]
    for sg in (1, -1):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=80, ring_count=40, radius=radio, location=(R*math.cos(sg*MEDIA), R*math.sin(sg*MEDIA), 0)); piezas.append(suave(bpy.context.object))
    bpy.ops.object.select_all(action='DESELECT')
    for x in piezas: x.select_set(True)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join(); o = bpy.context.object; o.data.materials.clear(); return o

def luces(k=1):
    mundo('#eaf2ff', .55*k); luz((-4.5, 5.5, 7), tam=4.2, energia=640*k); luz((5.5, 2.5, 5), tam=3, energia=150*k, color='#dffaf6'); luz((0, -6, 4.5), tam=5, energia=130*k, color='#cfe0ff')

def sombra(nombre, res, fuerza, desenfoque=70, color=(18, 40, 110)):
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_camera = False
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    luz((-1.6, 4.8, 8.5), tam=4.5, energia=800); recoge('z', -r-.5)
    s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = res//2; s.cycles.samples = 48; render('tmp-s')
    a = np.asarray(Image.open(AQUI+'/out/tmp-s.png').convert('RGBA').resize((res, res), Image.LANCZOS)).astype(float)[..., 3]
    y, x = np.mgrid[0:res, 0:res]/res; borde = np.clip(np.minimum.reduce([x, y, 1-x, 1-y])/.08, 0, 1)
    a = np.clip((a-12)/243, 0, 1)*borde*fuerza*255; z = np.zeros((res, res, 4), 'uint8'); z[..., :3] = color; z[..., 3] = a.astype('uint8')
    return Image.fromarray(z).filter(ImageFilter.GaussianBlur(res/desenfoque))

for que in CUALES:
    t = time.time()
    if que == 'color':
        nueva((RES, RES), MU); luces(); camara_orto((0, 0, 12), (0, 0, 0), ESC); o = anillo(); o.data.materials.append(degradado('#2657d8', '#12b8b0', -(R+r), R*math.cos(MEDIA)+r, rugosidad=.28, capa=.75)); render('anillo-color')
    elif que == 'blanco':
        # la pista: porcelana clara, algo más fina para que el color la cubra entera
        nueva((RES, RES), MU); luces(.86); camara_orto((0, 0, 12), (0, 0, 0), ESC); o = anillo(r*.985); o.data.materials.append(material('#e9f1ff', rugosidad=.34, capa=.55)); render('tmp-o')
        im = sombra('x', RES, .46, 60, (24, 62, 168)); im.alpha_composite(Image.open(AQUI+'/out/tmp-o.png').convert('RGBA')); im.save(AQUI+'/out/anillo-blanco.png')
    else:
        N = int(RES*BOLA/ESC); nueva((N, N), MU); luces(1); camara_orto((0, 0, 12), (0, 0, 0), BOLA)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=.78); o = suave(bpy.context.object); o.data.materials.append(material('#f7faff', rugosidad=.18, capa=1)); o.location = (0, 0, .3); render('tmp-o')
        im = sombra('x', N, .55, 34, (16, 44, 130)); im.alpha_composite(Image.open(AQUI+'/out/tmp-o.png').convert('RGBA')); im.save(AQUI+'/out/anillo-bola.png')
    print(que, round(time.time()-t, 1), 's', flush=True)
