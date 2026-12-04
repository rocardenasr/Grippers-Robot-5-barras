"""Escritor STEP AP214 (B-rep exacto con planos, cilindros, líneas y círculos).
Cada capa de cada cuerpo se escribe como un sólido cerrado (MANIFOLD_SOLID_BREP).
Soporta piezas sueltas y ensambles con instancias ubicadas."""
import numpy as np, datetime, unicodedata


def _ascii(t):
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode("ascii")


def _f(x):
    s = f'{x:.10G}'
    if 'E' not in s and '.' not in s:
        s += '.'
    return s


class StepFile:
    def __init__(self):
        self.lines = []; self.n = 0

    def e(self, s):
        self.n += 1; self.lines.append(f'#{self.n}={s};'); return self.n

    def pt(self, p):
        return self.e(f"CARTESIAN_POINT('',({_f(p[0])},{_f(p[1])},{_f(p[2])}))")

    def dr(self, d):
        d = np.asarray(d, float); d = d / np.linalg.norm(d)
        return self.e(f"DIRECTION('',({_f(d[0])},{_f(d[1])},{_f(d[2])}))")

    def ax(self, o, z, x):
        return self.e(f"AXIS2_PLACEMENT_3D('',#{self.pt(o)},#{self.dr(z)},#{self.dr(x)})")

    # ------------------------------------------------------------
    def solid_from_island(self, name, body, z0, z1, outer, inners):
        fr = body.fr
        o, ex, ey, ez = fr['o'], fr['x'], fr['y'], fr['z']
        W = lambda u, v, w: o + u * ex + v * ey + w * ez
        loops = [outer] + inners
        V = {}

        def vert(key, p):
            if key not in V:
                V[key] = self.e(f"VERTEX_POINT('',#{self.pt(p)})")
            return V[key]
        Eb, Et, Ev = {}, {}, {}
        for li, lp in enumerate(loops):
            n = len(lp)
            for i, s in enumerate(lp):
                p0 = s[1]
                vb = vert(('b', li, i), W(p0[0], p0[1], z0))
                vt = vert(('t', li, i), W(p0[0], p0[1], z1))
            for i, s in enumerate(lp):
                j = (i + 1) % n
                for lvl, zz, store in (('b', z0, Eb), ('t', z1, Et)):
                    va, vb_ = V[(lvl, li, i)], V[(lvl, li, j)]
                    pa, pb = W(*s[1], zz), W(*s[2], zz)
                    if s[0] == 'L':
                        d = pb - pa; ln = np.linalg.norm(d)
                        line = self.e(f"LINE('',#{self.pt(pa)},#{self.e(f'VECTOR({chr(39)}{chr(39)},#{self.dr(d)},{_f(ln)})')})")
                        store[(li, i)] = self.e(f"EDGE_CURVE('',#{va},#{vb_},#{line},.T.)")
                    else:
                        c, r, ccw = s[3], s[4], s[5]
                        cw = W(c[0], c[1], zz)
                        ref = pa - cw; ref /= np.linalg.norm(ref)
                        circ = self.e(f"CIRCLE('',#{self.ax(cw, ez, ref)},{_f(r)})")
                        store[(li, i)] = self.e(f"EDGE_CURVE('',#{va},#{vb_},#{circ},{'.T.' if ccw else '.F.'})")
                # aristas verticales
                p0 = s[1]
            for i, s in enumerate(lp):
                pa = W(s[1][0], s[1][1], z0)
                line = self.e(f"LINE('',#{self.pt(pa)},#{self.e(f'VECTOR({chr(39)}{chr(39)},#{self.dr(ez)},{_f(z1 - z0)})')})")
                Ev[(li, i)] = self.e(f"EDGE_CURVE('',#{V[('b', li, i)]},#{V[('t', li, i)]},#{line},.T.)")

        def oe(edge, fwd):
            return self.e(f"ORIENTED_EDGE('',*,*,#{edge},{'.T.' if fwd else '.F.'})")
        faces = []
        # tapa superior (normal +z): lazos tal cual
        bounds = []
        for li, lp in enumerate(loops):
            el = self.e("EDGE_LOOP('',(" + ','.join(f'#{oe(Et[(li, i)], True)}' for i in range(len(lp))) + "))")
            bounds.append(self.e(f"{'FACE_OUTER_BOUND' if li == 0 else 'FACE_BOUND'}('',#{el},.T.)"))
        pl = self.e(f"PLANE('',#{self.ax(W(0, 0, z1), ez, ex)})")
        faces.append(self.e(f"ADVANCED_FACE('',(" + ','.join(f'#{b}' for b in bounds) + f"),#{pl},.T.)"))
        # tapa inferior (normal -z): lazos invertidos
        bounds = []
        for li, lp in enumerate(loops):
            el = self.e("EDGE_LOOP('',(" + ','.join(f'#{oe(Eb[(li, i)], False)}' for i in reversed(range(len(lp)))) + "))")
            bounds.append(self.e(f"{'FACE_OUTER_BOUND' if li == 0 else 'FACE_BOUND'}('',#{el},.T.)"))
        pl = self.e(f"PLANE('',#{self.ax(W(0, 0, z0), -ez, ex)})")
        faces.append(self.e(f"ADVANCED_FACE('',(" + ','.join(f'#{b}' for b in bounds) + f"),#{pl},.T.)"))
        # caras laterales
        for li, lp in enumerate(loops):
            n = len(lp)
            for i, s in enumerate(lp):
                j = (i + 1) % n
                el = self.e("EDGE_LOOP('',(" + ','.join([f'#{oe(Eb[(li, i)], True)}', f'#{oe(Ev[(li, j)], True)}',
                                                         f'#{oe(Et[(li, i)], False)}', f'#{oe(Ev[(li, i)], False)}']) + "))")
                bound = self.e(f"FACE_OUTER_BOUND('',#{el},.T.)")
                if s[0] == 'L':
                    pa, pb = W(*s[1], z0), W(*s[2], z0)
                    t = (pb - pa) / np.linalg.norm(pb - pa)
                    nrm = np.cross(t, ez)
                    surf = self.e(f"PLANE('',#{self.ax(pa, nrm, t)})")
                    faces.append(self.e(f"ADVANCED_FACE('',(#{bound}),#{surf},.T.)"))
                else:
                    c, r, ccw = s[3], s[4], s[5]
                    cw = W(c[0], c[1], z0)
                    ref = W(*s[1], z0) - cw; ref /= np.linalg.norm(ref)
                    surf = self.e(f"CYLINDRICAL_SURFACE('',#{self.ax(cw, ez, ref)},{_f(r)})")
                    faces.append(self.e(f"ADVANCED_FACE('',(#{bound}),#{surf},{'.T.' if ccw else '.F.'})"))
        shell = self.e("CLOSED_SHELL('',(" + ','.join(f'#{x}' for x in faces) + "))")
        return self.e(f"MANIFOLD_SOLID_BREP('{name}',#{shell})")


def _header(fname, desc):
    ts = datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    return ["ISO-10303-21;", "HEADER;", f"FILE_DESCRIPTION(('{desc}'),'2;1');",
            f"FILE_NAME('{fname}','{ts}',(''),(''),'robot5b-prisma','robot5b-prisma','');",
            "FILE_SCHEMA(('AUTOMOTIVE_DESIGN { 1 0 10303 214 1 1 1 1 }'));", "ENDSEC;", "DATA;"]


def _context(S):
    lu = S.e("( LENGTH_UNIT() NAMED_UNIT(*) SI_UNIT(.MILLI.,.METRE.) )")
    au = S.e("( NAMED_UNIT(*) PLANE_ANGLE_UNIT() SI_UNIT($,.RADIAN.) )")
    su = S.e("( NAMED_UNIT(*) SI_UNIT($,.STERADIAN.) SOLID_ANGLE_UNIT() )")
    unc = S.e(f"UNCERTAINTY_MEASURE_WITH_UNIT(LENGTH_MEASURE(1.E-06),#{lu},'distance_accuracy_value','confusion accuracy')")
    ctx = S.e(f"( GEOMETRIC_REPRESENTATION_CONTEXT(3) GLOBAL_UNCERTAINTY_ASSIGNED_CONTEXT((#{unc})) "
              f"GLOBAL_UNIT_ASSIGNED_CONTEXT((#{lu},#{au},#{su})) REPRESENTATION_CONTEXT('Context #1','3D Context with UNIT and UNCERTAINTY') )")
    return ctx


def _product(S, appctx, name, desc=''):
    pctx = S.e(f"PRODUCT_CONTEXT('',#{appctx},'mechanical')")
    prod = S.e(f"PRODUCT('{name}','{name}','{desc}',(#{pctx}))")
    pdf = S.e(f"PRODUCT_DEFINITION_FORMATION('','',#{prod})")
    pdc = S.e(f"PRODUCT_DEFINITION_CONTEXT('part definition',#{appctx},'design')")
    pd = S.e(f"PRODUCT_DEFINITION('design','',#{pdf},#{pdc})")
    pds = S.e(f"PRODUCT_DEFINITION_SHAPE('','',#{pd})")
    return prod, pd, pds


def _style(S, solid, rgb, styled):
    col = S.e(f"COLOUR_RGB('',{_f(rgb[0])},{_f(rgb[1])},{_f(rgb[2])})")
    fasc = S.e(f"FILL_AREA_STYLE_COLOUR('',#{col})")
    fas = S.e(f"FILL_AREA_STYLE('',(#{fasc}))")
    ssfa = S.e(f"SURFACE_STYLE_FILL_AREA(#{fas})")
    sss = S.e(f"SURFACE_SIDE_STYLE('',(#{ssfa}))")
    ssu = S.e(f"SURFACE_STYLE_USAGE(.BOTH.,#{sss})")
    psa = S.e(f"PRESENTATION_STYLE_ASSIGNMENT((#{ssu}))")
    styled.append(S.e(f"STYLED_ITEM('color',(#{psa}),#{solid})"))


def _part_rep(S, part, ctx, styled):
    solids = []
    k = 0
    for b in part.bodies:
        for z0, z1, isl in b.slabs():
            for outer, inners in isl:
                k += 1
                sid = S.solid_from_island(f'{part.name}_{k}', b, z0, z1, outer, inners)
                solids.append(sid)
                _style(S, sid, part.color, styled)
    origin = S.ax((0, 0, 0), (0, 0, 1), (1, 0, 0))
    rep = S.e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{part.name}',(#{origin}," + ','.join(f'#{s}' for s in solids) + f"),#{ctx})")
    return rep, origin, len(solids)


RAW_STEP = {}      # clave step_externo -> ruta del STEP modificado (proximales)


def _raw_rep(S, part, ctx, styled):
    """incrusta los sólidos de un STEP existente (con su geometría exacta, sin tocarla)"""
    import re, sys
    sys.path.insert(0, '/home/claude/step')
    from leer_step import parse
    ents = parse(RAW_STEP[part.step_externo])
    roots = [k for k, (t, a) in ents.items() if t == 'MANIFOLD_SOLID_BREP']
    seen, order, stack = set(), [], list(roots)
    while stack:
        i = stack.pop()
        if i in seen:
            continue
        seen.add(i); order.append(i)
        t, a = ents[i]
        stack += [int(x) for x in re.findall(r'#(\d+)', a)]
    newid = {}
    for i in sorted(order):
        S.n += 1; newid[i] = S.n
        S.lines.append(None)
    for i in sorted(order):
        t, a = ents[i]
        body = a if t == 'COMPLEX' else f'{t}({a})'
        body = re.sub(r'#(\d+)', lambda m: f'#{newid[int(m.group(1))]}', body)
        S.lines[newid[i] - 1] = f'#{newid[i]}={body};'
    solids = [newid[r] for r in roots]
    for sid in solids:
        _style(S, sid, part.color, styled)
    origin = S.ax((0, 0, 0), (0, 0, 1), (1, 0, 0))
    rep = S.e(f"ADVANCED_BREP_SHAPE_REPRESENTATION('{part.name}',(#{origin}," + ','.join(f'#{s}' for s in solids) + f"),#{ctx})")
    return rep, origin, len(solids)


def write_part(path, part):
    S = StepFile()
    app = S.e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    S.e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app})")
    ctx = _context(S)
    prod, pd, pds = _product(S, app, part.name, part.desc)
    styled = []
    rep, origin, ns = _part_rep(S, part, ctx, styled)
    S.e(f"SHAPE_DEFINITION_REPRESENTATION(#{pds},#{rep})")
    S.e(f"PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(#{prod}))")
    S.e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(" + ','.join(f'#{s}' for s in styled) + f"),#{ctx})")
    with open(path, 'w', encoding='ascii') as fh:
        fh.write(_ascii('\n'.join(_header(path.split('/')[-1], part.desc or part.name) + S.lines + ["ENDSEC;", "END-ISO-10303-21;"]) + '\n'))
    return ns


def write_assembly(path, name, instances):
    """instances: lista de (part, R 3x3, t 3, nombre_instancia)"""
    S = StepFile()
    app = S.e("APPLICATION_CONTEXT('core data for automotive mechanical design processes')")
    S.e(f"APPLICATION_PROTOCOL_DEFINITION('international standard','automotive_design',2000,#{app})")
    ctx = _context(S)
    aprod, apd, apds = _product(S, app, name, 'ensamble')
    a_origin = S.ax((0, 0, 0), (0, 0, 1), (1, 0, 0))
    styled = []
    reps = {}
    prods = [aprod]
    placements = []
    for part, R, t, iname in instances:
        if part.name not in reps:
            prod, pd, pds = _product(S, app, part.name, part.desc)
            if getattr(part, 'step_externo', None):
                rep, origin, ns = _raw_rep(S, part, ctx, styled)
            else:
                rep, origin, ns = _part_rep(S, part, ctx, styled)
            S.e(f"SHAPE_DEFINITION_REPRESENTATION(#{pds},#{rep})")
            reps[part.name] = (pd, rep, origin)
            prods.append(prod)
        pd, rep, origin = reps[part.name]
        R = np.asarray(R, float)
        pl = S.ax(t, R[:, 2], R[:, 0])
        placements.append(pl)
        nauo = S.e(f"NEXT_ASSEMBLY_USAGE_OCCURRENCE('{iname}','{iname}','',#{apd},#{pd},$)")
        npds = S.e(f"PRODUCT_DEFINITION_SHAPE('Placement','Placement of an item',#{nauo})")
        idt = S.e(f"ITEM_DEFINED_TRANSFORMATION('','',#{origin},#{pl})")
        rr = S.e(f"( REPRESENTATION_RELATIONSHIP('','',#{rep},#ASMREP) REPRESENTATION_RELATIONSHIP_WITH_TRANSFORMATION(#{idt}) SHAPE_REPRESENTATION_RELATIONSHIP() )")
        S.e(f"CONTEXT_DEPENDENT_SHAPE_REPRESENTATION(#{rr},#{npds})")
    asr = S.e(f"SHAPE_REPRESENTATION('{name}',(#{a_origin}," + ','.join(f'#{p}' for p in placements) + f"),#{ctx})")
    S.lines = [l.replace('#ASMREP', f'#{asr}') for l in S.lines]
    S.e(f"SHAPE_DEFINITION_REPRESENTATION(#{apds},#{asr})")
    S.e("PRODUCT_RELATED_PRODUCT_CATEGORY('part',$,(" + ','.join(f'#{p}' for p in prods) + "))")
    S.e(f"MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION('',(" + ','.join(f'#{s}' for s in styled) + f"),#{ctx})")
    with open(path, 'w', encoding='ascii') as fh:
        fh.write(_ascii('\n'.join(_header(path.split('/')[-1], name) + S.lines + ["ENDSEC;", "END-ISO-10303-21;"]) + '\n'))
