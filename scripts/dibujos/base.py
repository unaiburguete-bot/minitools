"""Utilidades de Blender para los dibujos 3D de Clicivo (materiales, luces, cámara)."""
import bpy, math, os, sys
from mathutils import Vector, Matrix
AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTE = os.path.join(AQUI, "manrope-800.ttf")


def crear_fuente():
    """Blender no lee WOFF2: saca una Manrope 800 en TTF de la fuente de la web."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    origen = os.path.join(AQUI, "..", "..", "src", "assets", "manrope-latin.woff2")
    fuente = instancer.instantiateVariableFont(TTFont(origen), {"wght": 800}, overlap=instancer.OverlapMode.REMOVE)
    fuente.flavor = None
    fuente.save(FUENTE)


if not os.path.exists(FUENTE):
    crear_fuente()
os.makedirs(os.path.join(AQUI, "out"), exist_ok=True)


def lin(h, a=1.0):
    h = h.lstrip('#'); v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v) + (a,)

def mezcla(a, b, t):
    a, b = a.lstrip('#'), b.lstrip('#')
    return '#' + ''.join('%02x' % round(int(a[i:i+2], 16)*(1-t) + int(b[i:i+2], 16)*t) for i in (0, 2, 4))

def nueva(res=(512, 512), muestras=96):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = muestras
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = 6; s.cycles.caustics_reflective = False; s.cycles.caustics_refractive = False
    s.render.threads_mode = 'AUTO'
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = res; s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    w = bpy.data.worlds.new('Mundo'); s.world = w; w.use_nodes = True
    return s

def mundo(color='#ffffff', fuerza=.7):
    n = bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value = lin(color); n.inputs[1].default_value = fuerza

def luz(pos, objetivo=(0, 0, 0), tam=4, energia=500, color='#ffffff', forma='DISK', tam_y=None):
    d = bpy.data.lights.new('luz', 'AREA'); d.energy = energia; d.size = tam; d.shape = 'RECTANGLE' if tam_y else forma
    if tam_y: d.size_y = tam_y
    d.color = lin(color)[:3]
    o = bpy.data.objects.new('luz', d); bpy.context.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector(objetivo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    return o

def material(color, rugosidad=.32, capa=.55, metal=0, sub=0, nombre=None, emision=0, spec=.5):
    m = bpy.data.materials.new(nombre or color); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rugosidad; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = capa; b.inputs['Coat Roughness'].default_value = .07
    b.inputs['Specular IOR Level'].default_value = spec
    if sub:
        b.inputs['Subsurface Weight'].default_value = sub; b.inputs['Subsurface Radius'].default_value = (.3, .3, .3); b.inputs['Subsurface Scale'].default_value = .2
    if emision:
        b.inputs['Emission Color'].default_value = lin(color); b.inputs['Emission Strength'].default_value = emision
    return m

def degradado(a, b, x0, x1, eje='X', **k):
    """Material con degradado de a a b según una coordenada del objeto, interpolado como en SVG."""
    m = material(a, **k); t = m.node_tree; n = t.nodes
    tc = n.new('ShaderNodeTexCoord'); sep = n.new('ShaderNodeSeparateXYZ'); mr = n.new('ShaderNodeMapRange'); cr = n.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = x0; mr.inputs['From Max'].default_value = x1
    t.links.new(tc.outputs['Object'], sep.inputs[0]); t.links.new(sep.outputs[eje], mr.inputs['Value']); t.links.new(mr.outputs[0], cr.inputs[0])
    e = cr.color_ramp.elements; e[0].color = lin(a); e[0].position = 0; e[1].color = lin(b); e[1].position = 1
    for i in range(1, 6):
        x = e.new(i/6); x.color = lin(mezcla(a, b, i/6))
    t.links.new(cr.outputs[0], n['Principled BSDF'].inputs['Base Color'])
    return m

def suave(o, angulo=None):
    for p in o.data.polygons: p.use_smooth = True
    return o

def poner(o, mat, padre=None, loc=None, rot=None, esc=None):
    if mat is not None:
        o.data.materials.clear(); o.data.materials.append(mat)
    if loc is not None: o.location = loc
    if rot is not None: o.rotation_euler = [math.radians(v) for v in rot]
    if esc is not None: o.scale = esc if hasattr(esc, '__len__') else (esc,)*3
    if padre is not None: o.parent = padre
    return o

def recoge(plano='z', dist=-1.2, tam=30):
    """Pared invisible que solo recoge la sombra."""
    bpy.ops.mesh.primitive_plane_add(size=tam); o = bpy.context.object; o.is_shadow_catcher = True
    if plano == 'z': o.location = (0, 0, dist)
    else: o.location = (0, dist, 0); o.rotation_euler = (math.radians(90), 0, 0)
    return o

def camara_orto(pos, objetivo, escala, arriba='Y'):
    c = bpy.data.cameras.new('cam'); c.type = 'ORTHO'; c.ortho_scale = escala
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector(objetivo) - Vector(pos)).to_track_quat('-Z', arriba).to_euler()
    bpy.context.scene.camera = o
    return o

def camara(pos, objetivo=(0, 0, 0), lente=85):
    c = bpy.data.cameras.new('cam'); c.lens = lente
    o = bpy.data.objects.new('cam', c); bpy.context.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector(objetivo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.scene.camera = o
    return o

def render(nombre):
    bpy.context.scene.render.filepath = os.path.join(AQUI, 'out', nombre + '.png')
    bpy.ops.render.render(write_still=True)
