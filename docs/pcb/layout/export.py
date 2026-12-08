import pickle, zipfile
from lib import *
from silk import build_silk
from verify import make_pour, connectivity
B = pickle.load(open('board.pkl', 'rb'))
nets = ['GND'] + [n for n in B.nets() if n != 'GND']
NID = {n: i + 1 for i, n in enumerate(nets)}
def f(v): return ('%.4f' % v).rstrip('0').rstrip('.')
def netc(n): return '(net %d "%s")' % (NID[n], n) if n else ''
o = []
o.append('(kicad_pcb (version 20171130) (host pcbnew 5.1.12)')
o.append('  (general (thickness 1.6) (drawings 0) (tracks 0) (zones 0) (modules %d) (nets %d))' % (len(B.parts), len(nets) + 1))
o.append('  (page A4)')
o.append('  (layers (0 F.Cu signal) (31 B.Cu signal) (32 B.Adhes user) (33 F.Adhes user) (34 B.Paste user) (35 F.Paste user) (36 B.SilkS user) (37 F.SilkS user) (38 B.Mask user) (39 F.Mask user) (40 Dwgs.User user) (41 Cmts.User user) (42 Eco1.User user) (43 Eco2.User user) (44 Edge.Cuts user) (45 Margin user) (46 B.CrtYd user) (47 F.CrtYd user) (48 B.Fab user) (49 F.Fab user))')
o.append('  (setup (last_trace_width 0.3) (trace_clearance 0.2) (zone_clearance 0.3) (zone_45_only no) (trace_min 0.2) (via_size 0.8) (via_drill 0.4) (via_min_size 0.6) (via_min_drill 0.3) (uvia_size 0.3) (uvia_drill 0.1) (uvias_allowed no) (uvia_min_size 0.2) (uvia_min_drill 0.1) (edge_width 0.15) (segment_width 0.2) (pcb_text_width 0.3) (pcb_text_size 1.5 1.5) (mod_edge_width 0.15) (mod_text_size 1 1) (mod_text_width 0.15) (pad_size 1.524 1.524) (pad_drill 0.762) (pad_to_mask_clearance 0.05) (aux_axis_origin 0 0) (visible_elements FFFFFF7F) (pcbplotparams (layerselection 0x010fc_ffffffff) (usegerberextensions false) (usegerberattributes false) (usegerberadvancedattributes false) (creategerberjobfile false) (excludeedgelayer true) (linewidth 0.1) (plotframeref false) (viasonmask false) (mode 1) (useauxorigin false) (hpglpennumber 1) (hpglpenspeed 20) (hpglpendiameter 15) (psnegative false) (psa4output false) (plotreference true) (plotvalue true) (plotinvisibletext false) (padsonsilk false) (subtractmaskfromsilk false) (outputformat 1) (mirror false) (drillshape 1) (scaleselection 1) (outputdirectory "")))')
o.append('  (net 0 "")')
for n in nets: o.append('  (net %d "%s")' % (NID[n], n))
o.append('  (net_class Default "Default" (clearance 0.2) (trace_width 0.3) (via_dia 0.8) (via_drill 0.4) (uvia_dia 0.3) (uvia_drill 0.1)')
for n in nets: o.append('    (add_net "%s")' % n)
o.append('  )')
FONT = '(effects (font (size 0.8 0.8) (thickness 0.12)))'
for k, pt in enumerate(B.parts):
    o.append('  (module "MCucco:%s" (layer F.Cu) (tedit 5F000000) (tstamp 5F0%05d)' % (pt.name, k))
    o.append('    (at %s %s)' % (f(pt.x), f(pt.y)))
    off = -1.9 if pt.name not in ('MountingHole',) else -3
    o.append('    (fp_text reference "%s" (at 0 %s) (layer F.Fab) %s)' % (pt.ref, f(off), FONT))
    o.append('    (fp_text value "%s" (at 0 %s) (layer F.Fab) %s)' % (pt.value, f(-off), FONT))
    for (x1, y1, x2, y2) in pt.silk:
        o.append('    (fp_line (start %s %s) (end %s %s) (layer F.SilkS) (width 0.15))' % (f(x1 - pt.x), f(y1 - pt.y), f(x2 - pt.x), f(y2 - pt.y)))
    for p in pt.pads:
        lx, ly = p.x - pt.x, p.y - pt.y
        nc = netc(p.net)
        if p.npth:
            o.append('    (pad "" np_thru_hole circle (at %s %s) (size %s %s) (drill %s) (layers *.Cu *.Mask))' % (f(lx), f(ly), f(p.w), f(p.h), f(p.drill)))
        elif p.smd:
            o.append('    (pad %s smd rect (at %s %s) (size %s %s) (layers F.Cu F.Paste F.Mask) %s)' % (p.num, f(lx), f(ly), f(p.w), f(p.h), nc))
        else:
            dr = ('oval %s %s' % (f(p.drill[0]), f(p.drill[1]))) if isinstance(p.drill, tuple) else f(p.drill)
            o.append('    (pad %s thru_hole %s (at %s %s) (size %s %s) (drill %s) (layers *.Cu *.Mask) %s)' % (p.num, p.shape, f(lx), f(ly), f(p.w), f(p.h), dr, nc))
    o.append('  )')
# bordo scheda
for (a, b, c, d) in ((0, 0, W, 0), (W, 0, W, H), (W, H, 0, H), (0, H, 0, 0)):
    o.append('  (gr_line (start %s %s) (end %s %s) (layer Edge.Cuts) (width 0.15))' % (f(a), f(b), f(c), f(d)))
# serigrafia
for (x, y, s, size, ang, _f) in build_silk(B):
    o.append('  (gr_text "%s" (at %s %s%s) (layer F.SilkS) (effects (font (size %s %s) (thickness %s))))' % (s, f(x), f(y), (' %d' % ang) if ang else '', f(size), f(size), f(max(0.12, size * 0.15))))
# piste e vie
for t in B.tracks:
    ly = 'F.Cu' if t['layer'] == 0 else 'B.Cu'
    for (a, b) in zip(t['pts'], t['pts'][1:]):
        if abs(a[0] - b[0]) < 1e-9 and abs(a[1] - b[1]) < 1e-9: continue
        o.append('  (segment (start %s %s) (end %s %s) (width %s) (layer %s) (net %d))' % (f(a[0]), f(a[1]), f(b[0]), f(b[1]), f(t['w']), ly, NID[t['net']]))
for v in B.vias:
    o.append('  (via (at %s %s) (size %s) (drill %s) (layers F.Cu B.Cu) (net %d))' % (f(v['x']), f(v['y']), f(VIA_D), f(VIA_DR), NID[v['net']]))
# piano di massa inferiore
o.append('  (zone (net %d) (net_name "GND") (layer B.Cu) (tstamp 5F100000) (hatch edge 0.508)' % NID['GND'])
o.append('    (connect_pads (clearance 0.3))')
o.append('    (min_thickness 0.25)')
o.append('    (fill yes (arc_segments 16) (thermal_gap 0.3) (thermal_bridge_width 0.5))')
o.append('    (polygon (pts (xy 0.5 0.5) (xy 79.5 0.5) (xy 79.5 49.5) (xy 0.5 49.5)))')
o.append('  )')
o.append(')')
open('mcucco-ogn.kicad_pcb', 'w').write('\n'.join(o) + '\n')
z = zipfile.ZipFile('mcucco-ogn-easyeda.zip', 'w', zipfile.ZIP_DEFLATED)
z.write('mcucco-ogn.kicad_pcb'); z.close()
# controllo parentesi
txt = open('mcucco-ogn.kicad_pcb').read()
depth = 0; ok = True; instr = False
for ch in txt:
    if ch == '"': instr = not instr
    if instr: continue
    if ch == '(': depth += 1
    elif ch == ')':
        depth -= 1
        if depth < 0: ok = False
print('parentesi bilanciate:', ok and depth == 0, '| moduli', len(B.parts), '| piste', len(B.tracks), '| vie', len(B.vias), '| reti', len(nets))
