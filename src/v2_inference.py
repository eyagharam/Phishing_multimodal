"""Offline V2 inference; preserves the separate V1 adapter and its frozen assets."""
import importlib.util
import json
from pathlib import Path
import re
import sys
import threading
import numpy as np
import joblib
from src.app_inference import ROOT,InferenceEngine,read,sha,validate_url,MAX_UPLOAD_BYTES

class V2InferenceEngine:
    def __init__(self,folder=None):
        self.folder=Path(folder) if folder is not None else ROOT/'models/v2'
        self.lock=threading.RLock();self.models={};self.heads={}
        manifest=read(self.folder/'manifest.json')
        for name,expected in manifest['files'].items():
            path=(self.folder/name).resolve()
            if not path.is_relative_to(self.folder.resolve()) or sha(path)!=expected:raise RuntimeError('V2 model integrity failure: '+name)
        spec=importlib.util.spec_from_file_location('_phishark_v2_architecture',self.folder/'architecture.py')
        self.architecture=importlib.util.module_from_spec(spec);sys.modules[spec.name]=self.architecture;spec.loader.exec_module(self.architecture)
        self.torch=self.architecture.torch;self.torch.set_num_threads(2)
        self.v1=InferenceEngine() # Only verified extraction definitions and input validation are shared.
        self.frozen=read(self.folder/'frozen_v2.json');self.release=read(self.folder/'release.json')
        self.vocabulary=read(self.folder/'html_vocab.json');self.technical=read(self.folder/'technical_preprocess.json')
        self.scaler=joblib.load(self.folder/'fusion/scaler.joblib');self.selected=None
        if self.release['url_selected']!='U1_CNN_V2':self.selected=joblib.load(self.folder/'url_selected.joblib')
    def _model(self,name):
        if name not in self.models:
            module=self.architecture
            if name=='U1':model=module.MaskedSequenceCNN(257)
            elif name=='U2':model=module.MaskedSequenceCNN(len(self.vocabulary)+2)
            elif name=='U3':model=module.CompactImageCNN()
            else:model=module.DenseEncoder(42 if name=='U4' else 132)
            model.load_state_dict(self.torch.load(self.folder/name/'best.pt',map_location='cpu',weights_only=True));model.eval();self.models[name]=model
        return self.models[name]
    def _decision(self,p,threshold):return self.v1._decision(p,threshold)
    def _tensor(self,x,sequence=False):return self.torch.as_tensor(np.asarray(x),dtype=self.torch.long if sequence else self.torch.float32)
    def predict_url(self,url):
        url=validate_url(url)
        with self.lock,self.torch.inference_mode():
            name=self.release['url_selected']
            if self.selected is None:p=float(self.torch.sigmoid(self._model('U1')(self._tensor(self.architecture.url_array([url]),True)))[0])
            else:
                x=np.asarray([self.architecture.lexical(url)],np.float32) if name=='U1_lexical_hgb' else [self.architecture.norm(url)]
                p=float(self.selected.predict_proba(x)[0,1])
            threshold=self.frozen['external_url_policies'][name]['thresholds']['fpr05']
            if threshold is None:raise RuntimeError('Aucun seuil satisfaisant le budget de faux positifs n’a pu être gelé pour cette version.')
            return dict(input_kind='url_only',url=url,model_version='V2',experiment_id=self.release['experiment'],
                selected_url_candidate=name,modalities_present=['URL'],network_access=False,
                model_display_names={'U1':('CNN URL masqué V2' if name=='U1_CNN_V2' else 'URL V2 · '+name)},
                models={'U1':self._decision(p,threshold)},combinations={},ground_truth=None,
                warnings=['V2 expérimentale : les tests externes concernent les URL et annotations UCI/PhreshPhish, pas une analyse du site actif.'],
                target_status=self.release['calibration_joint_target_status'])
    def predict_archive(self,path,url_if_missing='',include_combinations=False):
        path=Path(path)
        if not path.is_file() or path.stat().st_size>MAX_UPLOAD_BYTES:raise ValueError('Archive absente ou supérieure à 32 Mio.')
        with self.lock,self.torch.inference_mode():
            scan=self.v1.namespace['read_archive'](path,96)
            if any(v is False for v in scan.get('declared_hash_checks',[])):raise ValueError('Empreintes déclarées de la capture incohérentes.')
            target=scan['data'].get('metadata.json',{}).get('target') or scan['data'].get('data/redirection.json',{}).get('original_url','')
            if target and url_if_missing and str(target).strip()!=str(url_if_missing).strip():raise ValueError('L’URL saisie diffère de celle de la capture.')
            target=target or url_if_missing
            if target:target=validate_url(target)
            raw=np.asarray(self.v1.namespace['extract_numeric'](scan['data']),np.float32)
            missing=~np.isfinite(raw);values=(np.where(missing,self.technical['median'],raw)-self.technical['mean'])/np.asarray(self.technical['scale'])
            words=[m[0] for m in re.finditer(r'\w+|[^\w\s]',str(scan['text']).lower())][:512]
            html=np.zeros((1,512),np.int64);html[0,:len(words)]=[self.vocabulary.get(w,1) for w in words]
            mask=np.asarray([[bool(target),bool(words) and scan['html_state']=='ok',scan['image_state']=='ok',bool((~missing).any())]],np.float32)
            if not mask.any():raise ValueError('La capture ne contient aucune modalité exploitable.')
            inputs=[self._tensor(self.architecture.url_array([target]),True),self._tensor(html,True),
                    self._tensor(np.asarray(scan['image'],np.float32)[None]/255),self._tensor(np.r_[values,missing].astype(np.float32)[None])]
            embeddings=[];probabilities=[];result={}
            for i,name in enumerate(['U1','U2','U3','U4']):
                if not mask[0,i]:embeddings.append(np.zeros((1,32),np.float32));probabilities.append(0.);continue
                model=self._model(name);encoded=model.encode(inputs[i]);embedding=encoded.numpy();probability=float(self.torch.sigmoid(model.head(encoded))[0])
                embeddings.append(embedding);probabilities.append(probability)
                result[name]=self._decision(probability,self.frozen['internal_policies'][name]['thresholds']['max_f1'])
            z=np.concatenate(embeddings+[mask],axis=1).astype(np.float32);p=np.asarray([probabilities],np.float32)
            mean=float((p*mask).sum()/mask.sum());result['M1']=self._decision(mean,self.frozen['internal_policies']['M1']['thresholds']['max_f1'])
            normalized=self.scaler.transform(z).astype(np.float32);middle=float(self.torch.sigmoid(self._model('M2')(self._tensor(normalized)))[0])
            result['M2']=self._decision(middle,self.frozen['internal_policies']['M2']['thresholds']['max_f1'])
            combos={}
            if include_combinations:
                for head in self.frozen['heads']:
                    choice=head['choice'];tag='_'.join(str(i+1) for i in choice);count=mask[:,choice].sum()
                    if not count:
                        for name in ['LATE_'+tag,head['name']]:combos[name]=dict(decision='Abstention',score=None,threshold=None)
                        continue
                    late=float((p[:,choice]*mask[:,choice]).sum()/count)
                    if head['name'] not in self.heads:self.heads[head['name']]=joblib.load(self.folder/'fusion'/f"{head['name']}.joblib")
                    linear=float(self.heads[head['name']].predict_proba(z[:,head['columns']])[0,1])
                    for name,score in [('LATE_'+tag,late),(head['name'],linear)]:combos[name]=self._decision(score,self.frozen['internal_policies'][name]['thresholds']['max_f1'])
            return dict(input_kind='capture',url=str(target),model_version='V2',experiment_id=self.release['experiment'],
                models=result,combinations=combos,modalities_present=[n for n,b in zip(['URL','HTML','IMAGE','TECH'],mask[0]) if b],
                warnings=scan['errors']+['La généralisation multimodale externe reste non validée.'],uniform_image=scan['uniform'],
                network_access=False,ground_truth=None)
    def predict_bytes(self,payload,url_if_missing='',include_combinations=False):
        if not payload or len(payload)>MAX_UPLOAD_BYTES:raise ValueError('Charger un ZIP de moins de 32 Mio.')
        import tempfile
        directory=ROOT/'artifacts/interface/tmp';directory.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=directory) as folder:
            path=Path(folder)/'capture.zip';path.write_bytes(payload);return self.predict_archive(path,url_if_missing,include_combinations)
