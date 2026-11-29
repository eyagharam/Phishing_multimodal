"""Carte d'occlusion de la capture : quelles zones font monter le score de la tête IMAGE (CLIP gelé + logistique).

Chaque zone d'une grille est masquée (gris neutre) ; la baisse du score par rapport à l'image complète
mesure la contribution de la zone. Méthode d'attribution simple et vérifiable (« occlusion sensitivity »),
sans gradient : elle décrit ce modèle sur cette capture, pas une cause du phishing.
"""
import io

import numpy as np

from src.v2.vision import encode


def occlusion_map(image,image_head,rows=4,cols=6,fill=(128,128,128)):
    """Retourne dict(base_score, deltas[rows][cols], png) ; delta > 0 : la zone pousse vers « phishing »."""
    from PIL import Image,ImageDraw
    image=image.convert('RGB');image.thumbnail((1280,1280));width,height=image.size
    boxes=[(int(c*width/cols),int(r*height/rows),int((c+1)*width/cols),int((r+1)*height/rows)) for r in range(rows) for c in range(cols)]
    variants=[image]
    for box in boxes:
        masked=image.copy();ImageDraw.Draw(masked).rectangle(box,fill=fill);variants.append(masked)
    scores=[]
    for start in range(0,len(variants),8):
        emb,_,_=encode(variants[start:start+8])
        emb=emb.astype(np.float16).astype(np.float32)  # même quantification que les caches d'entraînement
        scores+=list(image_head.predict_proba(emb)[:,1])
    base=float(scores[0]);deltas=np.array([base-s for s in scores[1:]]).reshape(rows,cols)
    return dict(base_score=base,deltas=deltas.round(4).tolist(),png=_overlay(image,deltas,boxes))


def _overlay(image,deltas,boxes):
    from PIL import Image,ImageDraw
    peak=float(np.abs(deltas).max()) or 1.
    layer=Image.new('RGBA',image.size,(0,0,0,0));draw=ImageDraw.Draw(layer)
    for value,box in zip(deltas.ravel(),boxes):
        strength=min(1.,abs(float(value))/peak)
        color=(220,38,38) if value>0 else (37,99,235)
        draw.rectangle(box,fill=color+(int(150*strength),),outline=(255,255,255,90))
    blended=Image.alpha_composite(image.convert('RGBA'),layer).convert('RGB')
    blended.thumbnail((960,960));buffer=io.BytesIO();blended.save(buffer,'PNG');return buffer.getvalue()
