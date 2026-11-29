"""Sonde de source, rééquilibrage et vocabulaire TEXT public du pack v2.1 (sans données réelles)."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

EXTENSION=Path(__file__).resolve().parents[1]/'extensions/binome_v2'
if str(EXTENSION) not in sys.path:sys.path.insert(0,str(EXTENSION))
from src.v2 import debias as D  # noqa: E402


def frame(n=400,seed=0):
    rng=np.random.default_rng(seed);label=np.repeat([0,1],n//2)
    source=np.where(label==0,rng.choice(['b1','b2'],n),rng.choice(['p1','p2'],n))
    return pd.DataFrame(dict(label=label,source_name=source,
        signe_source=(source=='b1')*10.+rng.normal(0,.1,n),          # distingue deux sources bénignes
        utile=label*3.+rng.normal(0,1,n),                            # informatif sur la classe, pas sur la source
        group=[f'g{i}' for i in range(n)]))


def test_probe_ranks_source_signature_first_and_drops_it():
    df=frame();probe=D.source_probe(df,['signe_source','utile'],np.arange(len(df)))
    assert probe.feature.iloc[0]=='signe_source' and probe.source_score.iloc[0]>.3
    assert float(probe.set_index('feature').source_score['utile'])<D.TAU
    cols,dropped=D.debiased_columns({'TECH':['signe_source','utile']+[f'c{i}' for i in range(5)]},probe)
    assert dropped==['signe_source'] and 'utile' in cols['TECH']


def test_debias_keeps_a_minimum_of_columns():
    probe=pd.DataFrame(dict(feature=['a','b'],source_score=[.9,.8]))
    cols,_=D.debiased_columns({'URL':['a','b']},probe)
    assert cols['URL']==['a','b']


def test_source_weights_equalise_sources_within_class():
    df=pd.DataFrame(dict(label=[0]*9+[1]*3,source_name=['a']*8+['b']+['p']*3))
    w=D.source_weights(df,np.arange(len(df)))
    assert np.isclose(w[:8].sum(),w[8]) and np.isclose(w.mean(),1)


def test_public_vocabulary_keeps_only_terms_shared_by_many_families():
    docs=['connexion compte banque']*60+['nom prenom privee']*3
    df=pd.DataFrame(dict(doc=docs,avail__html=1.,group=[f'f{i}' for i in range(63)]))
    vec=D.public_text_vectorizer(df,np.arange(len(df)),min_groups=50)
    terms=set(vec.vocabulary_)
    assert 'connexion' in terms and 'privee' not in terms and 'prenom' not in terms
