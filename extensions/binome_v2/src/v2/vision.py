"""Représentation visuelle gelée (CLIP ViT-B/32) et identification zéro-shot de la marque affichée.

Aucun entraînement : les poids publics OpenCLIP (LAION-2B) sont utilisés tels quels.
L'embedding de 512 valeurs alimente une tête légère ; la marque reconnue sert à la règle
« la page ressemble à une marque que le domaine ne possède pas ».
"""
from functools import lru_cache

import numpy as np

from src.url_guard import lists

MODEL='ViT-B-32';PRETRAINED='laion2b_s34b_b79k'
DISPLAY={'creditagricole':'Crédit Agricole','societegenerale':'Société Générale','bnpparibas':'BNP Paribas',
    'labanquepostale':'La Banque Postale','caisseepargne':"Caisse d'Épargne",'creditmutuel':'Crédit Mutuel',
    'bouyguestelecom':'Bouygues Telecom','laposte':'La Poste','impots':'impots.gouv.fr (French tax office)',
    'ameli':'Ameli (French health insurance)','antai':'ANTAI (French traffic fines)','franceconnect':'FranceConnect',
    'office365':'Microsoft Office 365','onedrive':'Microsoft OneDrive','steamcommunity':'Steam','steampowered':'Steam',
    'bankofamerica':'Bank of America','wellsfargo':'Wells Fargo','docusign':'DocuSign','paypal':'PayPal','dhl':'DHL',
    'ups':'UPS','usps':'USPS','sncf':'SNCF','lcl':'LCL','sfr':'SFR','icloud':'Apple iCloud','metamask':'MetaMask',
    'wetransfer':'WeTransfer','linkedin':'LinkedIn','whatsapp':'WhatsApp','fedex':'FedEx','ebay':'eBay'}
GENERIC=('a screenshot of an ordinary website','a screenshot of a blank or empty web page','a screenshot of an error page',
         'a screenshot of a news or blog website','a screenshot of an online shop','a screenshot of a company homepage',
         'a screenshot of a parked domain page','a screenshot of an encyclopedia article','a screenshot of a page full of text',
         'a screenshot of a search engine','a screenshot of a social media feed','a screenshot of a cookie consent banner',
         'a screenshot of a government or administration website','a screenshot of a forum or documentation page',
         'a screenshot of a video website','a screenshot of a captcha or bot verification page')
BRAND_THRESHOLD=.5
TEMPLATES=('a screenshot of the {} login page','a screenshot of the {} website','the {} logo',
           'a web page asking to sign in to {}','a screenshot of the official {} homepage')


def brand_names():
    return [b for b in lists()['brands']]


@lru_cache(maxsize=1)
def load():
    import open_clip,torch
    model,_,preprocess=open_clip.create_model_and_transforms(MODEL,pretrained=PRETRAINED)
    model.eval();tokenizer=open_clip.get_tokenizer(MODEL)
    # Ensemble de prompts : moyenne de plusieurs descriptions par marque (plus robuste qu'un prompt unique).
    def embed(texts):
        with torch.no_grad():
            e=model.encode_text(tokenizer(texts));e=e/e.norm(dim=-1,keepdim=True);m=e.mean(dim=0);return m/m.norm()
    brands=[embed([t.format(DISPLAY.get(b,b.capitalize())) for t in TEMPLATES]) for b in brand_names()]
    generic=[embed([g]) for g in GENERIC]
    return model,preprocess,torch.stack(brands+generic)


def square(image,fill=(255,255,255)):
    """Bordure blanche jusqu'au carré : CLIP voit toute la page (logo en haut à gauche compris)."""
    from PIL import Image
    image=image.convert('RGB');side=max(image.size)
    canvas=Image.new('RGB',(side,side),fill);canvas.paste(image,(0,0));return canvas


def encode(images):
    """images : liste de PIL. Retourne (embeddings normalisés float32 [n,512], probas marques [n,B], proba générique [n])."""
    import torch
    model,preprocess,text=load()
    batch=torch.stack([preprocess(square(i)) for i in images])
    with torch.no_grad():
        emb=model.encode_image(batch);emb=emb/emb.norm(dim=-1,keepdim=True)
        probs=(100*emb@text.T).softmax(dim=-1).numpy()
    n=len(brand_names())
    return emb.numpy().astype(np.float32),probs[:,:n],probs[:,n:].sum(axis=1)


def top_brand(brand_probs,generic_prob,threshold=.5):
    """Marque reconnue si sa probabilité dépasse le seuil et domine les descriptions génériques."""
    names=brand_names();index=int(np.argmax(brand_probs));p=float(brand_probs[index])
    return (names[index],p) if p>=threshold and p>generic_prob else (None,p)
