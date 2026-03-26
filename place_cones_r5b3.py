# 3DE4.script.name:    Cone Placer on 3D Points
# 3DE4.script.version: v2.0
# 3DE4.script.gui:     Main Window::Python
# 3DE4.script.comment: Tum solve edilmis 3D pointlerin uzerine koni yerlestirir.
# 3DE4.script.comment: Uyumluluk: 3DEqualizer4 R5B3+

import tde4
import math

# ─────────────────────────────────────────────────────────────
#  AYAR PENCERESI (blocking — kendi OK/Cancel butonu var)
# ─────────────────────────────────────────────────────────────
req = tde4.createCustomRequester()
tde4.addScaleWidget(req, "w_radius", "Taban Yaricapi", "DOUBLE", 0.01, 10.0, 0.5)
tde4.addScaleWidget(req, "w_height", "Yukseklik",      "DOUBLE", 0.01, 20.0, 1.8)
tde4.addScaleWidget(req, "w_sides",  "Kenar Sayisi",   "INT",    3,    32,   16)
tde4.addSeparatorWidget(req, "sep1")
tde4.addScaleWidget(req, "w_r", "Renk - Kirmizi (R)", "DOUBLE", 0.0, 1.0, 1.0)
tde4.addScaleWidget(req, "w_g", "Renk - Yesil   (G)", "DOUBLE", 0.0, 1.0, 0.0)
tde4.addScaleWidget(req, "w_b", "Renk - Mavi    (B)", "DOUBLE", 0.0, 1.0, 0.0)

# ret=1 → "Yerlestir" butonu, ret=0 → "Iptal"
ret = tde4.postCustomRequester(req, "Cone Placer - Ayarlar", 380, 0, "Yerlestir", "Iptal")

if ret != 1:
    tde4.deleteCustomRequester(req)
else:
    radius = float(tde4.getWidgetValue(req, "w_radius"))
    height = float(tde4.getWidgetValue(req, "w_height"))
    sides  = max(3, int(float(tde4.getWidgetValue(req, "w_sides"))))
    cr     = float(tde4.getWidgetValue(req, "w_r"))
    cg     = float(tde4.getWidgetValue(req, "w_g"))
    cb     = float(tde4.getWidgetValue(req, "w_b"))
    tde4.deleteCustomRequester(req)

    # ── Koni lokal geometrisi ─────────────────────────────────
    # Tepe noktasi ORIGIN'de [0,0,0], taban yukarda y=height
    # set3DModelPosition3D ile koni tepe noktasi, pointin uzerine oturur
    base_verts = []
    for i in range(sides):
        a = 2.0 * math.pi * i / sides
        base_verts.append([radius * math.cos(a), height, radius * math.sin(a)])
    apex = [0.0, 0.0, 0.0]

    placed  = 0
    skipped = 0

    for pg in tde4.getPGroupList():
        for pt in tde4.getPointList(pg):

            if not tde4.isPointCalculated3D(pg, pt):
                skipped += 1
                continue

            pos = tde4.getPointCalcPosition3D(pg, pt)
            if not pos:
                skipped += 1
                continue

            # ── Model olustur ─────────────────────────────────
            # num_vertices parametresi: sides (taban) + 1 (tepe)
            model = tde4.create3DModel(pg, sides + 1)

            # Vertex'leri ekle
            apex_idx = tde4.add3DModelVertex(pg, model, apex)
            base_idx = []
            for v in base_verts:
                base_idx.append(tde4.add3DModelVertex(pg, model, v))

            # Yan yuzler: tepe + iki komsu taban noktasi
            for i in range(sides):
                ni = (i + 1) % sides
                tde4.add3DModelFace(pg, model, [apex_idx, base_idx[i], base_idx[ni]])

            # Taban kapagi (fan)
            for i in range(1, sides - 1):
                tde4.add3DModelFace(pg, model, [base_idx[0], base_idx[i], base_idx[i + 1]])

            # Renk, isim, survey flag
            tde4.set3DModelColor(pg, model, cr, cg, cb, 1.0)
            tde4.set3DModelSurveyFlag(pg, model, 0)
            pt_name = tde4.getPointName(pg, pt)
            tde4.set3DModelName(pg, model, "Cone_" + str(pt_name))

            # ── Konumlama: tepe noktasini pointin 3D pozisyonuna tasi
            tde4.set3DModelPosition3D(pg, model, pos)

            placed += 1

    tde4.postQuestionRequester(
        "Cone Placer - Bitti",
        "Yerlestirilen koni: {}\nAtlanan nokta:     {}".format(placed, skipped),
        "Tamam", "")
