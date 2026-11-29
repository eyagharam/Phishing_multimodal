"""Fresh V2 encoders with masked pooling; no V1 weights or test-based selection."""
from pathlib import Path
import gc,hashlib,importlib.util,json,random,sys,time,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import Dataset,DataLoader
from sklearn.metrics import average_precision_score
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
from v2_audit_prepare import ACTIVE,OUT,PUB,save,sha,norm
from v2_train_baselines import load_data

class MaskedSequenceCNN(nn.Module):
    def __init__(self,vocabulary_size):
        super().__init__();self.embedding=nn.Embedding(vocabulary_size,24,padding_idx=0)
        self.convs=nn.ModuleList([nn.Conv1d(24,16,k,padding=k//2) for k in (3,5,7)])
        self.projection=nn.Sequential(nn.Linear(96,32),nn.ReLU(),nn.Dropout(.3));self.head=nn.Linear(32,1)
    def encode(self,x):
        mask=x.ne(0).unsqueeze(1);embedded=self.embedding(x).transpose(1,2)
        features=torch.cat([torch.relu(conv(embedded)) for conv in self.convs],dim=1)
        maximum=features.masked_fill(~mask,-1e4).amax(dim=2)
        maximum=torch.where(mask.any(dim=2),maximum,torch.zeros_like(maximum))
        average=(features*mask).sum(dim=2)/mask.sum(dim=2).clamp_min(1)
        return self.projection(torch.cat([maximum,average],dim=1))
    def forward(self,x):return self.head(self.encode(x)).squeeze(1)

class CompactImageCNN(nn.Module):
    def __init__(self):
        super().__init__();self.features=nn.Sequential(nn.Conv2d(3,12,5,stride=2,padding=2),nn.ReLU(),
            nn.Conv2d(12,24,3,stride=2,padding=1),nn.ReLU(),nn.Conv2d(24,32,3,stride=2,padding=1),nn.ReLU(),nn.AdaptiveAvgPool2d(1))
        self.projection=nn.Sequential(nn.Flatten(),nn.Linear(32,32),nn.ReLU(),nn.Dropout(.3));self.head=nn.Linear(32,1)
    def encode(self,x):return self.projection(self.features(x))
    def forward(self,x):return self.head(self.encode(x)).squeeze(1)

class DenseEncoder(nn.Module):
    def __init__(self,width):
        super().__init__();self.layers=nn.Sequential(nn.Linear(width,64),nn.ReLU(),nn.Dropout(.3),nn.Linear(64,32),nn.ReLU())
        self.head=nn.Linear(32,1)
    def encode(self,x):return self.layers(x)
    def forward(self,x):return self.head(self.encode(x)).squeeze(1)

class ArrayDataset(Dataset):
    def __init__(self,x,y,indices=None,sequence=False,image=False):
        self.x=x;self.y=np.asarray(y,np.float32);self.indices=np.arange(len(y)) if indices is None else np.asarray(indices)
        self.sequence=sequence;self.image=image
    def __len__(self):return len(self.indices)
    def __getitem__(self,i):
        j=self.indices[i]
        x=np.load(ROOT/self.x[j]).astype(np.float32)/255 if self.image else np.array(self.x[j],copy=True)
        return torch.as_tensor(x,dtype=torch.long if self.sequence else torch.float32),torch.tensor(self.y[j])

def url_array(urls):
    result=np.zeros((len(urls),256),np.uint16)
    for i,url in enumerate(urls):
        b=np.frombuffer(norm(url).encode('utf8')[:256],np.uint8).astype(np.uint16)+1;result[i,:len(b)]=b
    return result

def predict(model,dataset,embedding=False):
    model.eval();output=[]
    with torch.inference_mode():
        for x,_ in DataLoader(dataset,batch_size=128,shuffle=False,num_workers=0):
            z=model.encode(x) if embedding else torch.sigmoid(model(x));output.append(z.numpy())
    return np.concatenate(output)

def fit(name,factory,training,validations,epochs=10):
    random.seed(42);np.random.seed(42);torch.manual_seed(42)
    folder=OUT/'neural'/name;folder.mkdir(parents=True,exist_ok=True)
    source_hash=sha(Path(__file__))
    model=factory()
    completed=folder/'complete.json'
    if completed.exists():
        info=json.loads(completed.read_text(encoding='utf8'))
        assert info['source_sha256']==source_hash and info['checkpoint_sha256']==sha(folder/'best.pt')
        model.load_state_dict(torch.load(folder/'best.pt',map_location='cpu',weights_only=True));return model,info
    y=training.y[training.indices];positive=float(y.sum());assert positive and positive<len(y)
    loss_fn=nn.BCEWithLogitsLoss(pos_weight=torch.tensor((len(y)-positive)/positive))
    optimizer=torch.optim.AdamW(model.parameters(),lr=.001,weight_decay=.01)
    loader=DataLoader(training,batch_size=128,shuffle=True,num_workers=0)
    history=[];best=-1;stale=0;start=time.perf_counter();best_epoch=0
    for epoch in range(1,epochs+1):
        model.train();total=0.;n=0
        for x,labels in loader:
            optimizer.zero_grad(set_to_none=True);loss=loss_fn(model(x),labels);loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(),1.);optimizer.step()
            total+=float(loss.detach())*len(x);n+=len(x)
        aps={key:float(average_precision_score(dataset.y[dataset.indices],predict(model,dataset))) for key,dataset in validations.items()}
        score=float(np.mean(list(aps.values())));history.append(dict(epoch=epoch,loss=total/n,selection_AP=score,**{'AP_'+k:v for k,v in aps.items()}))
        pd.DataFrame(history).to_csv(folder/'history.csv',index=False)
        print(name,'epoch',epoch,'loss',round(total/n,5),'AP',aps,flush=True)
        if score>best+1e-5:
            best=score;best_epoch=epoch;stale=0;torch.save(model.state_dict(),folder/'best.pt')
        else:stale+=1
        if stale>=2:break
    model.load_state_dict(torch.load(folder/'best.pt',map_location='cpu',weights_only=True));model.eval()
    info=dict(status='TRAINED',model=name,best_epoch=best_epoch,validation_selection_AP=best,
        training_seconds=time.perf_counter()-start,parameters=sum(p.numel() for p in model.parameters()),
        source_sha256=source_hash,checkpoint_sha256=sha(folder/'best.pt'),split_sha256=sha(OUT/'internal_manifest.parquet'),
        train_n=len(training),validation_n={k:len(d) for k,d in validations.items()},v1_weights_loaded=False,test_used=False,seed=42)
    save(completed,info);return model,info

def main():
    threadpool_limits(2);torch.set_num_threads(2)
    frame,external,training,validation=load_data()
    order=json.loads((OUT/'encoded_row_order.json').read_text(encoding='utf8'))
    frame=frame.set_index('scan_id').loc[order].reset_index()
    masks=np.c_[frame.target_url.fillna('').ne(''),frame.html_state.eq('ok'),frame.image_state.eq('ok'),frame[[*json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']]].notna().any(axis=1)].astype(np.float32)
    np.save(OUT/'modality_masks.npy',masks)
    # Fixed byte vocabulary has no fit on validation, calibration or final test.
    train_urls=url_array(training.target_url);val_arrays={k:url_array(g.target_url) for k,g in validation.items()}
    model,info=fit('U1',lambda:MaskedSequenceCNN(257),ArrayDataset(train_urls,training.label_id,sequence=True),
        {k:ArrayDataset(val_arrays[k],g.label_id,sequence=True) for k,g in validation.items()})
    internal_urls=url_array(frame.target_url);internal_dataset=ArrayDataset(internal_urls,frame.label_id,sequence=True)
    np.save(OUT/'U1_embeddings.npy',predict(model,internal_dataset,True));np.save(OUT/'U1_probabilities.npy',predict(model,internal_dataset))
    for role in ['validation','calibration']:
        g=external.loc[external.split.eq(role)]
        np.save(OUT/f'U1_external_{role}.npy',predict(model,ArrayDataset(url_array(g.target_url),g.label_id,sequence=True)))
    del train_urls,val_arrays,internal_urls,internal_dataset,model;gc.collect()
    results=[info]
    # HTML is already encoded with a train-only vocabulary and collision-closed split.
    html=np.load(OUT/'html_encoded.npy',mmap_mode='r');vocabulary=json.loads((OUT/'html_vocab.json').read_text(encoding='utf8'))
    def ids(role,modality):return np.flatnonzero(frame.split.eq(role).to_numpy() & masks[:,modality].astype(bool))
    model,info=fit('U2',lambda:MaskedSequenceCNN(len(vocabulary)+2),ArrayDataset(html,frame.label_id,ids('train_encoder',1),sequence=True),
        dict(internal=ArrayDataset(html,frame.label_id,ids('validation',1),sequence=True)))
    dataset=ArrayDataset(html,frame.label_id,sequence=True)
    np.save(OUT/'U2_embeddings.npy',predict(model,dataset,True));np.save(OUT/'U2_probabilities.npy',predict(model,dataset))
    results.append(info);del model,dataset,html;gc.collect()
    # Technical imputation/scaling is fit strictly on internal encoder training.
    features=json.loads((ROOT/'models/preprocess.json').read_text(encoding='utf8'))['features']
    raw=frame[features].to_numpy(np.float32);missing=~np.isfinite(raw)
    train_ids=ids('train_encoder',3);median=np.nanmedian(raw[train_ids],axis=0);median=np.nan_to_num(median)
    filled=np.where(missing,median,raw);mean=filled[train_ids].mean(axis=0);scale=filled[train_ids].std(axis=0);scale[scale<1e-6]=1
    values=((filled-mean)/scale).astype(np.float32);x=np.c_[values,missing].astype(np.float32)
    save(OUT/'technical_preprocess.json',dict(features=features,median=median.tolist(),mean=mean.tolist(),scale=scale.tolist(),
        fit_ids_sha256=hashlib.sha256('\n'.join(frame.iloc[train_ids].scan_id).encode()).hexdigest()))
    for name,data in [('U4',x),('U4_values_mlp',values)]:
        model,info=fit(name,lambda width=data.shape[1]:DenseEncoder(width),ArrayDataset(data,frame.label_id,train_ids),
            dict(internal=ArrayDataset(data,frame.label_id,ids('validation',3))))
        dataset=ArrayDataset(data,frame.label_id)
        if name=='U4':np.save(OUT/'U4_embeddings.npy',predict(model,dataset,True))
        np.save(OUT/f'{name}_probabilities.npy',predict(model,dataset));results.append(info)
        del model,dataset;gc.collect()
    # Higher-resolution disk budget is measured; never silently upsample the 96px cache.
    import psutil,shutil
    from PIL import Image
    sampled=frame.iloc[ids('train_encoder',2)[:32]];start=time.perf_counter();resolutions=[]
    for row in sampled.itertuples():
        with zipfile.ZipFile(ROOT/'data/raw'/row.archive_filename) as z:
            member=next((n for n in z.namelist() if n.endswith('screenshot.png')),None)
            if member:
                with z.open(member) as f:
                    with Image.open(f) as image:resolutions.append(image.size);image.resize((128,128)).load()
    pilot=dict(rows=len(resolutions),seconds=time.perf_counter()-start,source_resolutions=resolutions,
        full_128_cache_bytes=int(len(frame)*3*128*128),free_disk_bytes=shutil.disk_usage(ROOT).free,
        torchvision_available=importlib.util.find_spec('torchvision') is not None,
        full_higher_resolution_status='BLOCKED_RESOURCE',pretrained_status='PARTIAL',
        reason='128px cache alone needs >3.3 GB; torchvision unavailable in the validated environment. Fresh compact 96px branch retained.')
    save(PUB/'image_pilot.json',pilot)
    paths=frame.image_relpath.to_numpy()
    model,info=fit('U3',CompactImageCNN,ArrayDataset(paths,frame.label_id,ids('train_encoder',2),image=True),
        dict(internal=ArrayDataset(paths,frame.label_id,ids('validation',2),image=True)))
    # Predict only available captures; absent slots get zero embeddings plus an explicit mask.
    present=np.flatnonzero(masks[:,2]);dataset=ArrayDataset(paths,frame.label_id,present,image=True)
    embedding=np.zeros((len(frame),32),np.float32);probability=np.zeros(len(frame),np.float32)
    embedding[present]=predict(model,dataset,True);probability[present]=predict(model,dataset)
    np.save(OUT/'U3_embeddings.npy',embedding);np.save(OUT/'U3_probabilities.npy',probability);results.append(info)
    for j,name in enumerate(['U1','U2','U3','U4']):
        e=np.load(OUT/f'{name}_embeddings.npy');e[masks[:,j]==0]=0;np.save(OUT/f'{name}_embeddings.npy',e)
    save(OUT/'neural_stage.json',dict(status='PASS',models=results,test_used_for_selection=False,
        final_external_test_opened=False,source_sha256=sha(Path(__file__))))
    pd.DataFrame(results).to_csv(PUB/'neural_training.csv',index=False)
    with (PUB/'EXECUTION_PROGRESS.md').open('a',encoding='utf8') as f:
        f.write('\n| 3/4/5/6 — nouvelles branches neuronales | PASS | U1/U2/U3/U4 depuis zéro et ablation U4 valeurs ; checkpoints choisis sur validation |\n')

if __name__=='__main__':main()
