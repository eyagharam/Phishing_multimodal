"""Read only URL/label metadata from official PhreshPhish Parquet byte ranges."""
from pathlib import Path
import hashlib,io,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.runtime'));sys.path.insert(0,str(ROOT/'scripts'))
import requests
import pandas as pd
import pyarrow.parquet as pq
from v2_audit_prepare import OUT,PUB,save

class RangeFile(io.RawIOBase):
    def __init__(self,url,size):
        super().__init__();self.url=url;self.size=size;self.position=0;self.session=requests.Session();self.transferred=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.position
    def seek(self,offset,whence=0):
        self.position=offset if whence==0 else self.position+offset if whence==1 else self.size+offset
        return self.position
    def read(self,n=-1):
        if n<0:n=self.size-self.position
        n=min(n,self.size-self.position)
        if n<=0:return b''
        start=self.position;end=start+n-1
        with self.session.get(self.url,headers={'Range':f'bytes={start}-{end}'},timeout=40,stream=True) as response:
            response.raise_for_status()
            if response.status_code!=206 or not response.headers.get('Content-Range','').startswith(f'bytes {start}-'):
                raise OSError('Server does not provide the requested exact byte range; do not download the full HTML file')
            data=response.raw.read(n+1)
        if len(data)!=n:raise OSError(f'Unexpected range length {len(data)} instead of {n}')
        self.position+=n;self.transferred+=n;return data
    def readinto(self,b):
        data=self.read(len(b));b[:len(data)]=data;return len(data)

def main():
    metadata_path=ROOT/'artifacts/v2_external/phresh_parquet_metadata.json'
    if not metadata_path.exists():
        response=requests.get('https://datasets-server.huggingface.co/parquet',params={'dataset':'phreshphish/phreshphish'},timeout=40)
        response.raise_for_status();metadata_path.parent.mkdir(parents=True,exist_ok=True);save(metadata_path,response.json())
    metadata=json.loads(metadata_path.read_text(encoding='utf8'))
    records=[];proof=[]
    try:
        for split in ['train','test']:
            files=sorted([r for r in metadata['parquet_files'] if r['split']==split],key=lambda r:r['filename'])[:3]
            for record in files:
                stream=RangeFile(record['url'],record['size']);parquet=pq.ParquetFile(stream)
                table=parquet.read(columns=['sha256','url','label','date'],use_threads=False)
                frame=table.to_pandas();frame['original_split']=split;records.append(frame)
                proof.append(dict(split=split,file=record['filename'],url=record['url'],file_bytes=record['size'],
                    transferred_bytes=stream.transferred,rows=len(frame),row_metadata_sha256=hashlib.sha256(frame.to_json(orient='records',date_format='iso').encode()).hexdigest()))
                print('PHRESH_URL_COLUMNS',split,record['filename'],len(frame),stream.transferred,flush=True)
        result=pd.concat(records,ignore_index=True)
        result.to_parquet(ROOT/'artifacts/v2_external/phresh_urls.parquet',index=False)
        save(PUB/'phresh_acquisition.json',dict(status='PASS_URL_ONLY',files=proof,
            license='CC BY 4.0 anti-phishing research',source='https://huggingface.co/datasets/phreshphish/phreshphish',
            malicious_sites_visited=False,html_downloaded=False,screenshots_available=False,
            selection='First three published Parquet shards per native split, fixed before model scoring; convenience sample'))
    except Exception as error:
        save(PUB/'phresh_acquisition.json',dict(status='BLOCKED_DATA',reason=type(error).__name__+': '+str(error),files=proof,
            partial_rows=sum(len(r) for r in records),malicious_sites_visited=False))
        print('PHRESH_BLOCKED',type(error).__name__,str(error),flush=True)

if __name__=='__main__':main()
