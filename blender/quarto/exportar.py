"""Leva o quarto para o jogo com a luz GRAVADA nas texturas (chamado por quarto.py --vista jogo).

  python3 blender/quarto/quarto.py --saida modelos/quarto --vista jogo      (--rascunho: rápido, para testar)

Piso (com tapete), paredes e teto viram fotos retas de cada superfície; móveis e brinquedos viram dois .glb leves,
cada um com uma textura que já traz cor x luz x sombra. No jogo é só mostrar: não custa luz nem sombra.
"""
import math, os, time
import bpy, bmesh
import numpy as np
from mathutils import Vector
import medidas as M
SX, SY, SZ = M.SALA


def rodar(sc, G, extra, saida, rasc):
    t0 = time.time(); diz = lambda *a: print('[quarto]', f'{time.time()-t0:.0f}s', *a, flush=True)
    os.makedirs(saida, exist_ok=True)
    vis = sc.view_settings; vis.view_transform = 'AgX'; vis.look = 'AgX - Medium High Contrast'; vis.exposure = .55
    r = sc.render; r.engine = 'CYCLES'; r.film_transparent = False; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 88
    c = sc.cycles; c.use_denoising = True; c.use_adaptive_sampling = True; c.max_bounces = 6; c.sample_clamp_indirect = 6
    q = 4 if rasc else 1
    antes = extra[0]; pecas = [o for o in G['casca'] if o not in antes]                 # peitoril, varão, cortinas (e vidro)
    vidro = [o for o in pecas if o.data.materials[0].name.startswith('vidro')]; pecas = [o for o in pecas if o not in vidro]
    # os quadros e a tomada são criados antes da janela: ficam na foto da parede
    chapas = [o for o in G['casca'] if o not in pecas] + G['tapete']
    moveis = pecas + sum((G[k] for k in ('cama', 'criado', 'mesa', 'cadeira', 'guarda', 'estante')), [])
    colunas = [o for o in G['pista'] if o.name.startswith('caixa')]; brinq = G['brinquedos'] + colunas
    # ---- fotos retas do quarto
    for o in bpy.data.objects:
        if o.type in ('MESH', 'CURVE') and o.name != 'fora': o.visible_camera = o in chapas
    cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.type = 'ORTHO'; cam.clip_start = .001
    for nome, pos, rot, w, h, px in (('piso', (SX/2, SY/2, 1.2), (0, 0, 0), SX, SY, 4096), ('norte', (SX/2, 2.5, SZ/2), (90, 0, 0), SX, SZ, 2048), ('sul', (SX/2, 2.5, SZ/2), (90, 0, 180), SX, SZ, 1536),
                                     ('oeste', (3, SY/2, SZ/2), (90, 0, 90), SY, SZ, 1536), ('leste', (3, SY/2, SZ/2), (90, 0, -90), SY, SZ, 1024), ('teto', (SX/2, SY/2, 1.5), (180, 0, 0), SX, SY, 768)):
        co.location = pos; co.rotation_euler = [math.radians(a) for a in rot]; cam.ortho_scale = w; r.resolution_x = px//q; r.resolution_y = round(px*h/w)//q
        c.samples = 8 if rasc else 20 if nome == 'piso' else 40
        r.filepath = f'{saida}/{nome}.jpg'; bpy.ops.render.render(write_still=True); diz(nome)
    for o in bpy.data.objects: o.visible_camera = True
    # ---- móveis e brinquedos: uma malha + uma textura cada
    dg = bpy.context.evaluated_depsgraph_get()
    def juntar(nome, objs, tam):
        novos = []
        for i, o in enumerate(objs):
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
            if not me.polygons: continue
            n = len(me.vertices); a = me.attributes.new('co0', 'FLOAT_VECTOR', 'POINT'); v = np.empty(n*3, 'f'); me.vertices.foreach_get('co', v); a.data.foreach_set('vector', v)
            b = me.attributes.new('rnd', 'FLOAT', 'POINT'); b.data.foreach_set('value', np.full(n, (i*.618034) % 1, 'f'))
            me.transform(o.matrix_world); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update(); fora = []
            for f in bm.faces:       # tira o que ninguém vê: embaixo e encostado na parede
                p, k = f.calc_center_median(), f.normal
                if (k.z < -.9 and p.z < .04) or (k.y > .9 and p.y > SY-.02) or (k.x < -.9 and p.x < .02): fora.append(f)
            bmesh.ops.delete(bm, geom=fora, context='FACES'); bm.to_mesh(me); bm.free()
            x = bpy.data.objects.new(nome, me); sc.collection.objects.link(x); novos.append(x)
        for o in objs: bpy.data.objects.remove(o)
        bpy.ops.object.select_all(action='DESELECT')
        for x in novos: x.select_set(True)
        bpy.context.view_layer.objects.active = novos[0]; bpy.ops.object.join(); o = bpy.context.object; o.name = nome
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='uv'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0012, area_weight=0); bpy.ops.object.mode_set(mode='OBJECT')
        o.data.calc_loop_triangles(); diz(nome, len(o.data.loop_triangles), 'triângulos'); return o, tam//q
    pares = [juntar('moveis', moveis, 4096), juntar('brinquedos', brinq, 2048)]
    r.bake.margin = 6; r.bake.use_selected_to_active = False; c.use_denoising = False; c.use_adaptive_sampling = False
    for o, tam in pares:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        def grava(tipo, filtro, px, am):
            im = bpy.data.images.new(o.name+tipo, px, px, alpha=False, float_buffer=True, is_data=True)
            for sl in o.material_slots:
                nt = sl.material.node_tree; t = nt.nodes.get('alvo') or nt.nodes.new('ShaderNodeTexImage'); t.name = 'alvo'; t.image = im; nt.nodes.active = t
            c.samples = am; bpy.ops.object.bake(type=tipo, **({'pass_filter': filtro} if filtro else {})); a = np.empty(px*px*4, 'f'); im.pixels.foreach_get(a); bpy.data.images.remove(im); diz(o.name, tipo, px); return a.reshape(px, px, 4)[..., :3]
        cor = grava('DIFFUSE', {'COLOR'}, tam, 1); luz = grava('DIFFUSE', {'DIRECT', 'INDIRECT'}, tam//2, 8 if rasc else 72); em = grava('EMIT', None, tam//2, 1)
        m = (luz.sum(2, keepdims=True) > 0).astype('f'); a, b = np.zeros_like(luz), np.zeros_like(m)    # limpa o chuvisco sem misturar com o vazio
        for i, j, k in ((0, 0, 4), (0, 1, 2), (1, 0, 2), (0, -1, 2), (-1, 0, 2), (1, 1, 1), (1, -1, 1), (-1, 1, 1), (-1, -1, 1)): a += k*np.roll(luz, (i, j), (0, 1)); b += k*np.roll(m, (i, j), (0, 1))
        luz = a/np.maximum(b, 1); dobro = lambda v: v.repeat(2, 0).repeat(2, 1)
        f = np.ones((tam, tam, 4), 'f'); f[..., :3] = cor*dobro(luz)+np.minimum(dobro(em), 1.6)
        im = bpy.data.images.new(o.name, tam, tam, float_buffer=True); im.pixels.foreach_set(f.ravel()); im.update(); im.save_render(f'{saida}/{o.name}.jpg', scene=sc)
    # ---- .glb em unidades do jogo, centro do quarto na origem
    for o, _ in pares:
        me = o.data; me.materials.clear(); [me.attributes.remove(me.attributes[k]) for k in ('co0', 'rnd')]
        for v in me.vertices: v.co = (v.co-Vector((SX/2, SY/2, 0)))*M.ESCALA
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=f'{saida}/{o.name}.glb', use_selection=True, export_normals=False, export_materials='NONE', export_animations=False, export_yup=True)
    diz('pronto')
