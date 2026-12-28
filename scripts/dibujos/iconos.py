"""Dibujos 3D de Clicivo. Cada función i_… modela uno.
Uso: python scripts/dibujos/iconos.py 480 64 [nombre,nombre…]   (los grandes, a 760)
"""
import math, os, sys, time
from base import *
import bpy, bmesh
from mathutils import Vector

RES = int(sys.argv[1]); MU = int(sys.argv[2]); PEDIDOS = sys.argv[3].split(',') if len(sys.argv) > 3 else None

AZUL, TURQ, ROSA, NARANJA, VIOLETA, ROJO, NEGRO, CIAN, ORO, VERDE, BLANCO, HIELO = '#2657d8', '#12b8b0', '#f2307c', '#ff8a2b', '#7b4dff', '#f0303a', '#16181f', '#29e6e0', '#ffb716', '#13a06f', '#ffffff', '#e9f1ff'

grupo = None
def G(o, mat, loc=(0, 0, 0), rot=(0, 0, 0), esc=None):
    poner(o, mat, grupo, loc, rot, esc); return o

def bisel(o, ancho, seg=6):
    m = o.modifiers.new('b', 'BEVEL'); m.width = ancho; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(40); m.harden_normals = False
    suave(o); return o

def caja(w, h, d, radio=.12, esquina=None, seg=6):
    """Caja en el plano XY. `esquina` redondea las cuatro esquinas vistas de frente; `radio`, todos los cantos."""
    if esquina:
        n = 14; pts = []
        for cx, cy, a0 in ((w/2-esquina, h/2-esquina, 0), (-w/2+esquina, h/2-esquina, 90), (-w/2+esquina, -h/2+esquina, 180), (w/2-esquina, -h/2+esquina, 270)):
            for i in range(n+1):
                a = math.radians(a0 + 90*i/n); pts.append((cx+esquina*math.cos(a), cy+esquina*math.sin(a)))
        return prisma(pts, d, radio, seg)
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = (w, h, d); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return bisel(o, radio, seg)

def prisma(pts, d, radio=.08, seg=6):
    """Polígono extruido, centrado en Z, con los cantos redondeados."""
    me = bpy.data.meshes.new('p'); bm = bmesh.new()
    vs = [bm.verts.new((x, y, -d/2)) for x, y in pts]; f = bm.faces.new(vs)
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, d), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('p', me); bpy.context.collection.objects.link(o)
    m = o.modifiers.new('b', 'BEVEL'); m.width = radio; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(60)
    suave(o)
    w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o

def redondear(pts, r, n=10):
    """Redondea las esquinas de un polígono. r puede ser una lista."""
    out = []; N = len(pts)
    for i, p in enumerate(pts):
        rr = r[i] if hasattr(r, '__len__') else r
        a, b = Vector(pts[i-1]) - Vector(p), Vector(pts[(i+1) % N]) - Vector(p)
        if rr <= 0: out.append(tuple(p)); continue
        ua, ub = a.normalized(), b.normalized(); ang = ua.angle(ub); t = min(rr/math.tan(ang/2), a.length*.49, b.length*.49); rr = t*math.tan(ang/2)
        c = Vector(p) + (ua+ub).normalized()*(rr/math.sin(ang/2)); s = Vector(p)+ua*t; e = Vector(p)+ub*t
        a0 = math.atan2(s.y-c.y, s.x-c.x); a1 = math.atan2(e.y-c.y, e.x-c.x); da = (a1-a0+math.pi) % (2*math.pi) - math.pi
        out += [(c.x+rr*math.cos(a0+da*k/n), c.y+rr*math.sin(a0+da*k/n)) for k in range(n+1)]
    return out

def cil(r, h, radio=.05, seg=5, lados=96):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=lados); return bisel(bpy.context.object, radio, seg)

def bola(r): bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r); return suave(bpy.context.object)

def toro(R, r): bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=128, minor_segments=32); return suave(bpy.context.object)

def tubo(pts, r, cerrado=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 10; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u = cerrado
    for i, p in enumerate(pts): s.points[i].co = (*p, 0, 1) if len(p) == 2 else (*p, 1)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); hijos = [o]
    if not cerrado:
        for p in (pts[0], pts[-1]):
            b = bola(r); b.location = (*p, 0) if len(p) == 2 else p; hijos.append(b)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    for h in hijos[1:]: h.select_set(True)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    if len(hijos) > 1: bpy.ops.object.join()
    return suave(bpy.context.object)

def texto(s, tam=1, ext=.12, bev=.035, sep=1.0):
    c = bpy.data.curves.new('x', 'FONT'); c.body = s; c.font = bpy.data.fonts.load(FUENTE); c.size = tam; c.extrude = ext; c.bevel_depth = bev; c.bevel_resolution = 5; c.resolution_u = 16
    c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = sep; c.offset = -bev*.6
    o = bpy.data.objects.new('x', c); bpy.context.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o = bpy.context.object
    # centrado óptico por la caja real
    vs = [v.co for v in o.data.vertices]; cx = (min(v.x for v in vs)+max(v.x for v in vs))/2; cy = (min(v.y for v in vs)+max(v.y for v in vs))/2
    for v in o.data.vertices: v.co.x -= cx; v.co.y -= cy
    suave(o); m = o.modifiers.new('n', 'WEIGHTED_NORMAL'); return o

def inflado(f, lim=1.5, n=90, esc=1, suaviza=2):
    """Superficie implícita f(x,y,z)=0 con marching cubes."""
    import numpy as np; from skimage import measure
    g = np.linspace(-lim, lim, n); X, Y, Z = np.meshgrid(g, g, g, indexing='ij'); v, t, *_ = measure.marching_cubes(f(X, Y, Z), 0, spacing=(g[1]-g[0],)*3); v = (v - lim)*esc
    me = bpy.data.meshes.new('i'); me.from_pydata(v.tolist(), [], t[:, ::-1].tolist()); me.update(); o = bpy.data.objects.new('i', me); bpy.context.collection.objects.link(o)
    m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = suaviza*4
    return suave(o)

def corazon():
    # forma clásica: ancha en X, alto en Y, volumen en Z
    return inflado(lambda x, y, z: -((x**2 + 2.25*z**2 + (y*1.02)**2 - 1)**3 - x**2*(y*1.02)**3 - .1125*z**2*(y*1.02)**3), 1.45, 110)

def letra_c(r, grosor, z):
    """La C del logotipo: el mismo arco, con la abertura a la derecha."""
    a = math.asin(16/23); return tubo([(r*math.cos(a+(2*math.pi-2*a)*k/80), r*math.sin(a+(2*math.pi-2*a)*k/80), z) for k in range(81)], grosor)

def moneda(simbolo=None, r=.62, mat=None):
    """Moneda de frente (eje Z) con el canto en relieve. Sin símbolo lleva la C del logotipo, que vale para euros y para dólares."""
    m1, m2 = material(ORO, .28, .8), material('#ffcf4a', .3, .8)
    o1 = G(cil(r, .2, .06), m1); o2 = G(cil(r*.8, .22, .03), m2); o3 = G(texto(simbolo, r*1.25, .05, .02), material('#e08a00', .3, .6), (0, 0, .13)) if simbolo else G(letra_c(.6*r, .12*r, .11), material('#ee9400', .3, .7))
    e = bpy.data.objects.new('moneda', None); bpy.context.collection.objects.link(e); e.parent = grupo
    for o in (o1, o2, o3): o.parent = e
    return e

def triangulo(lado=1.7, d=.5, radio=.3, mat=None):
    h = lado*math.sqrt(3)/2; pts = redondear([(-h/3, lado/2), (-h/3, -lado/2), (2*h/3, 0)], radio, 14); return prisma(pts, d, min(.2, d*.42), 9)

# ---- Los iconos. Cada función deja las piezas en `grupo` y devuelve (giro, escala de cámara, objetivo).
def i_corazon():
    G(corazon(), material(ROSA, .24, .9)); return (-12, -18, -10), 3.3
def suelta(giro):
    # moneda con la C del logotipo, sin divisa
    r = 1.25; m1, m2 = material(ORO, .28, .8), material('#ffcf4a', .3, .8)
    G(cil(r, .3, .09), m1); G(cil(r*.8, .33, .04), m2); G(letra_c(.62*r, .15, .17), material('#ee9400', .3, .7)); return giro, 3.1
def i_moneda_a(): return suelta((-24, -34, 12))
def i_moneda_b(): return suelta((30, 38, -16))
def i_moneda_c(): return suelta((-10, 52, 24))
def i_letras():
    G(texto('Aa', 2.55, .24, .075, .92), material(VIOLETA, .28, .8)); return (-14, -22, 6), 3.5
def i_espacio():
    G(caja(2.7, 1.25, .5, .14, .26), material('#ffd3e6', .4, .4), (0, 0, -.18)); G(caja(2.36, .95, .34, .12, .22), material(BLANCO, .35, .5), (0, .04, .16))
    G(tubo([(-.62, .16), (-.62, -.12), (.62, -.12), (.62, .16)], .062), material(ROSA, .3, .6), (0, .02, .345)); return (-26, -16, 8), 3.4
def i_contador():
    G(texto('150', 1.95, .24, .07, .95), material(NARANJA, .28, .8)); return (-14, -20, 6), 3.4
def i_foto():
    G(caja(2.5, 2.0, .26, .09, .3), material(BLANCO, .4, .5)); G(caja(2.16, 1.66, .1, .03, .18), material('#ff9d4d', .5, .3), (0, 0, .1))
    G(prisma(redondear([(-1.06, -.8), (-.36, .22), (.16, -.42), (.5, -.02), (1.06, -.8)], [.1, .14, .05, .14, .1]), .12, .04), material(ROSA, .4, .4), (0, 0, .17))
    G(cil(.24, .12, .04), material('#ffe082', .35, .5), (.5, .42, .17)); return (-14, -22, 7), 3.4
def seguidor(fondo, figura):
    G(caja(2.7, 1.9, .5, .16, .5), material(fondo, .28, .8), (0, .16, 0)); G(prisma(redondear([(-.5, -.5), (.35, -.5), (-.42, -1.18)], [.02, .02, .1]), .4, .12), material(fondo, .28, .8), (-.1, -.12, 0))
    G(bola(.3), material(figura, .35, .5), (0, .5, .36), esc=(1, 1, .7)); G(prisma([(.58*math.cos(math.radians(a)), .5*math.sin(math.radians(a))) for a in range(0, 181, 6)], .3, .1), material(figura, .35, .5), (0, -.32, .32)); return (-12, -20, 6), 3.6
def i_seguidor(): return seguidor(ROSA, BLANCO)
def i_seguidor_claro(): return seguidor('#f8faff', ROSA)
def i_qr():
    G(caja(2.4, 2.4, .3, .1, .3), material(BLANCO, .4, .5)); n = material(AZUL, .3, .7)
    for x, y in ((-.62, .62), (.62, .62), (-.62, -.62)):
        for a in (-.26, .26): G(caja(.14, .66, .16, .04), n, (x+a, y, .2)); G(caja(.66, .14, .16, .04), n, (x, y+a, .2))
        G(caja(.2, .2, .16, .05), n, (x, y, .2))
    for x, y in ((.44, -.44), (.8, -.44), (.62, -.62), (.44, -.8), (.8, -.8), (0, .62), (0, .2), (-.62, 0), (-.3, 0), (.36, 0), (.8, 0), (0, -.3), (0, -.72)): G(caja(.2, .2, .16, .05), n, (x, y, .2))
    return (-14, -22, 7), 3.5
def play(color):
    G(triangulo(2.3, .66, .42), material(color, .24, .9), (-.12, .1, 0)); m = moneda(r=.62); m.location = (.92, -.78, .52); m.rotation_euler = (math.radians(6), math.radians(16), math.radians(-8)); return (-10, -22, 6), 3.7
def i_play(): return play(ROJO)
def i_play_claro():
    r = play('#f7f9ff')
    for x, y, z, k in ((-1.02, -1.02, .3, .4), (1.22, .62, -.2, .36)):
        m = moneda(r=k); m.location = (x, y, z); m.rotation_euler = (math.radians(-10), math.radians(-22 if x < 0 else 24), math.radians(14 if x < 0 else -18))
    return r[0], 3.9
def i_movil():
    G(caja(1.42, 2.7, .3, .1, .34), material(NEGRO, .3, .8)); G(caja(1.2, 2.46, .1, .03, .24), material(ROJO, .4, .4), (0, 0, .13)); G(triangulo(.86, .2, .16), material(BLANCO, .3, .6), (-.02, 0, .24)); return (-14, -26, 12), 3.4
def i_reloj():
    G(cil(1.22, .5, .16, 8), material(ROJO, .28, .8)); G(cil(1.0, .2, .05), material(BLANCO, .4, .4), (0, 0, .2))
    for k in range(4): a = math.radians(90*k); G(caja(.09, .2, .06, .03), material('#ffb3b6', .4, .3), (.78*math.sin(a), .78*math.cos(a), .31), (0, 0, -90*k))
    G(tubo([(0, 0), (0, .56)], .062), material(NEGRO, .35, .5), (0, 0, .36)); G(tubo([(0, 0), (.42, -.2)], .062), material(NEGRO, .35, .5), (0, 0, .4)); G(bola(.11), material(ROJO, .3, .6), (0, 0, .42))
    G(cil(.17, .34, .05), material('#c81f28', .3, .7), (0, 1.36, 0), (90, 0, 0)); return (-14, -22, 8), 3.4
def i_monedas():
    for k, (dx, dz, g) in enumerate([(0, 0, 0), (.07, .02, 8), (-.05, -.02, 15), (.04, .03, 4)]):
        a = G(cil(.95, .3, .07, 5), material(ORO if k % 2 == 0 else '#ffc83a', .26, .85), (dx, -.72+.33*k, dz), (90, 0, 0))
    m = moneda(r=.72); m.location = (.34, .98, .42); m.rotation_euler = (math.radians(-8), math.radians(-14), math.radians(-12)); return (16, -20, 0), 3.7
def i_nota():
    for dx, c, z in ((-.11, CIAN, -.2), (.11, '#ff2f5e', -.1), (0, NEGRO, 0)):
        m = material(c, .24, .85); dy = .08 if c == CIAN else -.08 if c != NEGRO else 0
        G(bola(.52), m, (-.52+dx, -.92+dy, z), (0, 0, 24), (1.12, .86, .55)); G(tubo([(-.06, -.86), (-.06, 1.1)], .15), m, (dx, dy, z))
        G(tubo([(-.06, 1.1), (.1, .86), (.42, .66), (.7, .42), (.78, .1), (.68, -.16)], .17), m, (dx, dy, z))
    return (-10, -20, 6), 3.6
def i_nota_clara():
    for dx, c, z in ((-.11, CIAN, -.2), (.11, '#ff2f5e', -.1), (0, BLANCO, 0)):
        m = material(c, .24, .85); dy = .08 if c == CIAN else -.08 if c != BLANCO else 0
        G(bola(.52), m, (-.52+dx, -.92+dy, z), (0, 0, 24), (1.12, .86, .55)); G(tubo([(-.06, -.86), (-.06, 1.1)], .15), m, (dx, dy, z))
        G(tubo([(-.06, 1.1), (.1, .86), (.42, .66), (.7, .42), (.78, .1), (.68, -.16)], .17), m, (dx, dy, z))
    return (-10, -20, 6), 3.6
def i_bocadillo():
    G(caja(2.5, 1.8, .46, .16, .55), material(NEGRO, .26, .85), (0, .2, 0)); G(prisma(redondear([(.42, -.5), (-.4, -.5), (.5, -1.14)], [.02, .02, .1]), .38, .12), material(NEGRO, .26, .85), (.1, -.1, 0))
    for k, c in enumerate((CIAN, BLANCO, '#ff2f5e')): G(bola(.2), material(c, .28, .7), (-.62+.62*k, .22, .26), esc=(1, 1, .7))
    return (-12, 20, -6), 3.4
def i_nomina():
    G(caja(1.9, 2.5, .14, .05, .16), material(BLANCO, .45, .35)); G(caja(1.9, .62, .16, .05, .16), material(AZUL, .3, .7), (0, .94, .02))
    for k, w in enumerate((1.36, 1.36, .9)): G(caja(w, .13, .06, .03), material('#b9ccf6', .5, .2), (-.68+w/2, .32-.32*k, .09))
    m = moneda('€', .56); m.location = (.62, -.86, .42); m.rotation_euler = (0, math.radians(14), math.radians(-8)); return (-14, -22, 7), 3.6
def i_maletin():
    G(caja(2.6, 1.75, .8, .2, .26), material(AZUL, .28, .8), (0, -.18, 0)); G(tubo([(-.52, .62), (-.52, 1.0), (-.4, 1.14), (.4, 1.14), (.52, 1.0), (.52, .62)], .1), material('#17388f', .3, .7))
    G(caja(2.64, .16, .84, .05), material('#17388f', .35, .5), (0, -.04, 0)); G(caja(.46, .4, .2, .07, .1), material(ORO, .28, .8), (0, -.06, .42)); return (-14, -24, 6), 3.5
def i_despido():
    G(caja(2.3, 2.3, .4, .14, .32), material(BLANCO, .4, .5), (0, -.08, 0)); G(caja(2.3, .72, .42, .14, .3), material(ROJO, .28, .8), (0, .74, .015))
    for x in (-.6, .6): G(tubo([(x, 1.0), (x, 1.36)], .09), material('#17388f', .3, .7), (0, 0, .12))
    G(texto('33', 1.05, .06, .025, .92), material(AZUL, .3, .7), (0, -.46, .24)); return (-14, -22, 7), 3.5
def i_sombrilla():
    n = 10; R = 1.42
    for k in range(n):
        me = bpy.data.meshes.new('g'); bm = bmesh.new(); a0, a1 = 2*math.pi*k/n, 2*math.pi*(k+1)/n; f = []
        for i in range(9):
            t = i/8*math.radians(66); rr, z = R*math.sin(t)/math.sin(math.radians(66)), .95*(math.cos(t)-math.cos(math.radians(66)))/(1-math.cos(math.radians(66)))
            f.append([bm.verts.new((rr*math.cos(a0+(a1-a0)*j/6), z, rr*math.sin(a0+(a1-a0)*j/6))) for j in range(7)])
        for i in range(8):
            for j in range(6):
                try: bm.faces.new((f[i][j], f[i][j+1], f[i+1][j+1], f[i+1][j]))
                except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o)
        s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .07; suave(o); G(o, material(AZUL if k % 2 else BLANCO, .32, .6), (0, .3, 0))
    G(bola(.12), material(ORO, .28, .8), (0, 1.3, 0)); G(tubo([(0, 1.1), (0, -1.35)], .06), material('#f3f6ff', .35, .5)); G(bola(.6), material('#ffd98a', .6, .1), (0, -1.38, 0), esc=(1.5, .34, 1.1)); return (22, 0, -14), 3.7
def i_calculadora():
    G(caja(1.9, 2.6, .46, .15, .32), material(AZUL, .28, .8)); G(caja(1.5, .62, .12, .04, .13), material('#d6fbf5', .35, .5), (0, .78, .22))
    for f in range(3):
        for c in range(3): G(caja(.4, .36, .2, .08, .11), material(ORO if (f, c) == (2, 2) else BLANCO, .35, .5), (-.53+.53*c, .14-.5*f, .25))
    return (-14, -24, 8), 3.5
def i_casa():
    G(caja(1.85, 1.4, 1.4, .1), material(BLANCO, .4, .4), (0, -.5, 0)); G(prisma(redondear([(-1.32, .1), (0, 1.26), (1.32, .1)], [.14, .16, .14]), 1.7, .12), material(VERDE, .28, .8), (0, .02, 0))
    G(caja(.5, .82, .16, .06, .12), material(ORO, .3, .7), (-.34, -.78, .7)); G(caja(.48, .48, .14, .05, .08), material('#9fe6cf', .3, .7), (.44, -.36, .7)); return (18, -28, 0), 3.7
def i_planta():
    G(cil(1.05, .3, .08), material(ORO, .26, .85), (0, -1.1, 0), (90, 0, 0)); G(cil(1.0, .3, .08), material('#ffc83a', .26, .85), (.05, -.78, .03), (90, 0, 0))
    G(tubo([(0, -.7), (.02, -.2), (0, .3), (.04, .62)], .085), material('#0c7a55', .35, .5))
    def hoja():
        n = 26; pts = [(max(0, math.sin(math.pi*i/n))**.8*.36*(1 if s else -1), 1.25*i/n) for s in (1, 0) for i in (range(n+1) if s else range(n-1, 0, -1))]; return prisma(pts, .2, .085, 6)
    G(hoja(), material(VERDE, .26, .85), (.02, .02, 0), (0, 0, 58)); G(hoja(), material('#23c18b', .26, .85), (.02, .26, .06), (0, 0, -52)); G(hoja(), material('#1bb07f', .26, .85), (.04, .5, .02), (0, 0, 8), .72); return (14, -18, 0), 3.7
def i_etiqueta():
    G(prisma(redondear([(-1.5, 0), (-.72, .86), (1.3, .86), (1.3, -.86), (-.72, -.86)], [.2, .2, .22, .22, .2]), .36, .12), material(VERDE, .28, .8)); G(cil(.17, .4, .03), material('#0a6a4a', .4, .3), (-.86, 0, .01)); G(texto('%', 1.25, .05, .025), material(BLANCO, .35, .5), (.36, 0, .2)); return (-14, -20, 22), 3.5
def i_iva():
    G(texto('%', 3.2, .3, .09), material(TURQ, .28, .8)); return (-14, -24, 6), 3.4
def i_libro():
    G(caja(1.95, 2.5, .16, .06, .14), material(AZUL, .28, .8), (0, 0, .3)); G(caja(1.84, 2.36, .46, .03, .06), material('#fffaf0', .6, .1), (.03, 0, 0)); G(caja(1.95, 2.5, .16, .06, .14), material(AZUL, .28, .8), (0, 0, -.3)); G(caja(.18, 2.5, .74, .07), material('#17388f', .3, .7), (-.93, 0, 0))
    G(caja(1.0, .15, .05, .02), material(BLANCO, .4, .4), (.1, .62, .39)); G(caja(.66, .15, .05, .02), material('#9fd8ff', .4, .4), (-.07, .3, .39)); return (-14, 26, -8), 3.6
def i_pdf():
    G(prisma(redondear([(-.95, 1.25), (.42, 1.25), (.95, .72), (.95, -1.25), (-.95, -1.25)], [.16, .04, .04, .16, .16]), .2, .06), material(BLANCO, .42, .4)); G(prisma(redondear([(.42, 1.25), (.42, .72), (.95, .72)], [.02, .12, .02]), .22, .05), material('#c9d8fb', .4, .4), (0, 0, .03)); G(caja(1.5, .66, .2, .06, .14), material(ROJO, .3, .7), (-.24, -.52, .14)); G(texto('PDF', .5, .04, .015, .95), material(BLANCO, .4, .4), (-.24, -.52, .26))
    for k, w in enumerate((1.1, .78)): G(caja(w, .12, .05, .02), material('#c9d8fb', .5, .2), (-.62+w/2, .5-.3*k, .11))
    return (-14, -22, 7), 3.5
def i_calendario():
    G(caja(2.4, 2.3, .4, .14, .34), material(BLANCO, .4, .5), (0, -.08, 0)); G(caja(2.4, .74, .42, .14, .3), material(ROJO, .28, .8), (0, .72, .015))
    for x in (-.62, .62): G(tubo([(x, 1.0), (x, 1.36)], .09), material(NEGRO, .3, .7), (0, 0, .12))
    G(texto('1', 1.2, .06, .025), material(NEGRO, .3, .7), (-.1, -.46, .24)); return (-14, -22, 7), 3.6
def barras(colores):
    for k, h in enumerate((.7, 1.15, 1.6, 2.3)): G(caja(.52, h, .52, .13, .16), material(colores[k], .28, .8), (-1.02+.68*k, -1.15+h/2, 0))
    G(bola(.3), material(ORO, .24, .9), (1.02, 1.52, 0)); return (12, -24, 0), 3.7
def i_barras(): return barras(['#ff9cc4', '#ff6ba6', '#fb4a90', ROSA])
def i_barras_verdes(): return barras(['#9be3c9', '#5fd0a8', '#2bb585', VERDE])
def i_cliente(): return seguidor(VERDE, BLANCO)
def i_diana():
    for k, (r0, col) in enumerate(((1.3, ROJO), (.98, BLANCO), (.66, ROJO), (.32, BLANCO))): G(cil(r0, .3, .07), material(col, .28, .7), (0, 0, .09*k))
    e = bpy.data.objects.new('dardo', None); bpy.context.collection.objects.link(e); e.parent = grupo; e.location = (0, 0, .42); e.rotation_euler = (math.radians(-42), math.radians(46), 0)
    for o, m, l in ((cil(.05, .9, .02), material('#e9eefc', .3, .5), (0, 0, .45)), (cil(.13, .7, .05), material(AZUL, .28, .8), (0, 0, 1.15))): poner(o, m, e, l)
    for a in (0, 90): poner(caja(.52, .07, .46, .03), material(ORO, .3, .7), e, (0, 0, 1.62), (0, 0, a))
    return (-10, -14, 0), 3.7
def i_llave():
    m = material(ORO, .24, .9); G(toro(.6, .2), m, (-.86, 0, 0)); G(tubo([(-.24, 0), (1.45, 0)], .17), m); G(caja(.26, .52, .28, .08), m, (.92, -.3, 0)); G(caja(.26, .4, .28, .08), m, (1.34, -.26, 0))
    G(prisma(redondear([(-.42, .06), (0, .42), (.42, .06), (.42, -.36), (-.42, -.36)], [.05, .07, .05, .07, .07]), .24, .07), material(VERDE, .28, .8), (-1.5, -.92, .1)); G(tubo([(-1.46, -.12), (-1.52, -.5)], .045), material('#d9e4f7', .3, .6), (0, 0, .04)); return (-14, -18, 28), 3.8
def i_billete():
    for k, (g, col) in enumerate(((-9, '#0c7a55'), (-2, '#12936a'), (6, '#1bb07f'))):
        G(caja(2.6, 1.36, .13, .05, .16), material(col, .34, .6), (-.05+.06*k, -.18+.17*k, -.3+.26*k), (0, 0, g))
    e = bpy.data.objects.new('b', None); bpy.context.collection.objects.link(e); e.parent = grupo; e.location = (.07, .16, .3); e.rotation_euler = (0, 0, math.radians(6))
    poner(caja(2.28, 1.06, .04, .015, .1), material('#8fe0c3', .4, .4), e, (0, 0, 0)); poner(caja(2.16, .94, .05, .015, .08), material('#1bb07f', .34, .6), e, (0, 0, .005)); poner(cil(.4, .1, .03), material('#e9fff6', .35, .5), e, (0, 0, .03)); poner(texto('€', .62, .03, .012), material('#0c7a55', .35, .5), e, (0, 0, .11))
    return (-24, -20, 4), 3.6
def i_hucha():
    m = material('#ff7fb0', .28, .8); o2 = material('#f2307c', .3, .7)
    G(bola(1.0), m, (0, 0, 0), esc=(1.18, .96, .92))
    for x in (-.62, .58):
        for z in (-.42, .42): G(cil(.22, .5, .08), m, (x, -.9, z), (90, 0, 0))
    G(cil(.34, .42, .1), o2, (-1.12, -.06, 0), (0, 90, 0))
    for z in (-.13, .13): G(bola(.06), material('#8d1246', .4, .4), (-1.33, -.04, z))
    for z in (-.44, .44): G(bola(.085), material(NEGRO, .2, .9), (-.86, .3, z))
    for z in (-.4, .4): G(prisma(redondear([(-.2, 0), (.24, 0), (-.08, .46)], [.05, .05, .08]), .14, .05), m, (-.44, .74, z), (0, 0, 14))
    G(toro(.17, .055), m, (1.2, .16, 0)); G(caja(.6, .1, .14, .03), material('#8d1246', .4, .4), (.12, .95, 0)); q = moneda('€', .44); q.location = (.12, 1.34, 0); q.rotation_euler = (0, 0, math.radians(-10)); return (10, 24, 0), 3.8
def i_megafono():
    # cono abierto hacia la izquierda
    def cono(r0, r1, h, col, x, grosor=.07):
        me = bpy.data.meshes.new('k'); bm = bmesh.new(); N = 96; a = [bm.verts.new((-h/2, r1*math.cos(2*math.pi*i/N), r1*math.sin(2*math.pi*i/N))) for i in range(N)]; b = [bm.verts.new((h/2, r0*math.cos(2*math.pi*i/N), r0*math.sin(2*math.pi*i/N))) for i in range(N)]
        for i in range(N): bm.faces.new((a[i], a[(i+1) % N], b[(i+1) % N], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('k', me); bpy.context.collection.objects.link(o); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = grosor; suave(o); return G(o, material(col, .28, .8), (x, .12, 0))
    cono(.34, 1.05, 1.5, BLANCO, -.42); t = G(toro(1.05, .1), material(ROJO, .28, .8), (-1.17, .12, 0), (0, 90, 0)); G(cil(.98, .06, .02), material('#c81f28', .5, .2), (-.98, .12, 0), (0, 90, 0)); G(bola(.3), material(ORO, .28, .8), (-1.0, .12, 0), esc=(.9, 1, 1))
    G(cil(.38, .74, .1), material(ROJO, .28, .8), (.62, .12, 0), (0, 90, 0)); G(cil(.3, .24, .08), material('#c81f28', .3, .7), (1.06, .12, 0), (0, 90, 0)); G(caja(.34, .86, .3, .1, .12), material('#c81f28', .3, .7), (.5, -.56, 0), (0, 0, 12)); return (8, 34, -10), 3.7
def i_contrato():
    G(caja(1.95, 2.5, .14, .05, .16), material(BLANCO, .45, .35), (-.12, 0, 0))
    for k, w in enumerate((.9, 1.4, 1.4, 1.1)): G(caja(w, .13, .06, .03), material(AZUL if k == 0 else '#b9ccf6', .45, .3), (-.82+w/2, .86-.32*k, .09))
    G(tubo([(-.78, -.86), (-.6, -.62), (-.46, -.9), (-.3, -.66), (-.14, -.88), (.1, -.78)], .035), material('#17388f', .3, .6), (0, 0, .1))
    e = bpy.data.objects.new('boli', None); bpy.context.collection.objects.link(e); e.parent = grupo; e.location = (.16, -.72, .16); e.rotation_euler = (math.radians(-52), math.radians(34), 0)
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=.03, radius2=.15, depth=.34); poner(suave(bpy.context.object), material(ORO, .28, .8), e, (0, 0, .17)); poner(cil(.15, 1.5, .04), material(AZUL, .26, .85), e, (0, 0, 1.08)); poner(cil(.155, .2, .05), material('#17388f', .3, .7), e, (0, 0, 1.86)); return (-12, -16, 6), 3.7
def i_pin():
    r0, y0, tip = .95, .42, -1.36; a = math.acos(r0/(y0-tip)); ini = -math.pi/2 + a
    pts = [(r0*math.cos(ini+(2*math.pi-2*a)*k/60), y0+r0*math.sin(ini+(2*math.pi-2*a)*k/60)) for k in range(61)]
    pts += redondear([(pts[-1][0]*.6, pts[-1][1]*.6+tip*.4), (0, tip), (pts[0][0]*.6, pts[0][1]*.6+tip*.4)], [0, .16, 0], 10)[1:-1]
    G(prisma(pts, .62, .2, 9), material(AZUL, .26, .85)); G(cil(.42, .74, .1), material(BLANCO, .35, .5), (0, .46, .02)); return (-12, -26, 8), 3.5

TODOS = [n[2:] for n in dir() if n.startswith('i_')]
import numpy as np
from PIL import Image, ImageFilter
def leer(n): return Image.open(os.path.join(AQUI, 'out', n + '.png')).convert('RGBA')
for nombre in PEDIDOS or TODOS:
    t = time.time(); nueva((RES, RES), MU); mundo('#eef3ff', .62)
    luz((-4.5, 5.5, 7), tam=4.2, energia=640); luz((5.5, 1.5, 5), tam=3, energia=170, color='#e6f6ff'); luz((0, -6, 4.5), tam=5, energia=120, color='#d9e4ff')
    grupo = bpy.data.objects.new('grupo', None); bpy.context.collection.objects.link(grupo)
    giro, escala = globals()['i_'+nombre](); grupo.rotation_euler = [math.radians(v) for v in giro]
    camara((0, 0, 20), (0, 0, 0), 36*20/(escala*1.2)); bpy.context.scene.camera.data.sensor_width = 36
    render('o-'+nombre)
    for o in bpy.data.objects:
        if o.type == 'MESH': o.visible_camera = False
    for o in [o for o in bpy.data.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
    luz((-1.5, 4.6, 8.5), tam=4.5, energia=700)
    p = recoge('z', -.95); p.visible_camera = True
    s = bpy.context.scene; s.render.resolution_x = s.render.resolution_y = RES//2; s.cycles.samples = max(24, MU//2); render('s-'+nombre)
    a = np.asarray(leer('s-'+nombre).resize((RES, RES), Image.LANCZOS)).astype(float)[..., 3]
    y, x = np.mgrid[0:RES, 0:RES]/RES; borde = np.clip(np.minimum.reduce([x, y, 1-x, 1-y])/.09, 0, 1)
    a = np.clip((a-14)/241, 0, 1)*borde*.7*255
    sombra = np.zeros((RES, RES, 4), 'uint8'); sombra[..., :3] = (18, 32, 84); sombra[..., 3] = a.astype('uint8')
    im = Image.fromarray(sombra).filter(ImageFilter.GaussianBlur(RES/90)); im.alpha_composite(leer('o-'+nombre)); im.save(os.path.join(AQUI, 'out', 'i-'+nombre+'.png'))
    print(nombre, round(time.time()-t, 1), 's', flush=True)
