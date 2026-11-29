"""Real offline application checks, only after FULL packaging; no score fitting."""
from pathlib import Path
import json,sys,time,hashlib
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'.runtime'))
import pandas as pd
from src.companion_inference import CompanionInferenceEngine,EXTENSION,available
def main():
    if not available():raise RuntimeError('The FULL packaged extension is required, never use smoke.')
    engine=CompanionInferenceEngine();known=pd.read_csv(EXTENSION/'resultats_a_renvoyer/v2/sanity_urls_v2.csv')
    checks=[]
    for url in ['https://www.facebook.com/','https://www.google.com/','https://www.github.com/']:
        start=time.perf_counter();result=engine.predict_url(url);elapsed=time.perf_counter()-start
        for name,item in result['models'].items():
            expected=known.loc[known.url.eq(url)&known.model.eq(name)]
            if len(expected)!=1:raise RuntimeError('Missing public diagnostic reference')
            delta=abs(item['score']-float(expected.iloc[0].score))
            assert delta<1e-10 and abs(item['threshold']-float(expected.iloc[0].threshold))<1e-12
            checks.append(dict(input=url,model=name,difference=delta,score=item['score'],threshold=item['threshold'],decision=item['decision'],bridge_wall_seconds=elapsed))
    captures=[]
    for label in ['benign','phishing']:
        file=ROOT/'artifacts/v3/demo'/(label+'.zip');start=time.perf_counter()
        result=engine.predict_archive(file);elapsed=time.perf_counter()-start
        assert result['model_version']=='BINOME_FULL' and 'FUSION_STACK_NOTEXT' in result['models']
        assert result['network_access'] is False and not result['combinations']
        captures.append(dict(annotation=label,models=result['models'],bridge_wall_seconds=elapsed,
            note='Known local demonstration, not a new benchmark; end-to-end process startup included.'))
    from streamlit.testing.v1 import AppTest
    app=AppTest.from_file(str(ROOT/'app.py'),default_timeout=45).run()
    assert not app.exception
    app.selectbox(key='model_version').set_value('Binôme · FULL CLIP et stacking').run()
    app.text_input(key='url_value').set_value('https://www.facebook.com/')
    app.button[0].click().run(timeout=60)
    assert not app.exception
    assert any('garde-fou' in x.value.lower() for x in app.info)
    assert any('HGB URL' in x.label for x in app.metric)
    proof=dict(status='PASS_OFFLINE_APP',url_comparisons=checks,captures=captures,
        streamlit_companion_submission_passed=True,live_capture_enabled=False,
        production_security_certified=False,independent_benchmark=False)
    proof['source_sha256']={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in ['app.py','src/companion_inference.py','scripts/companion_worker.py']}
    proof['bundle_sha256']=json.loads((EXTENSION/'resultats_a_renvoyer/v2/models/bundle_manifest.json').read_text(encoding='utf8'))['bundle_sha256']
    out=ROOT/'reports/final/APP_RUNTIME_VALIDATION.json';out.write_text(json.dumps(proof,indent=2,ensure_ascii=False,allow_nan=False),encoding='utf8')
    print('FINAL_APP_VALIDATED',len(checks),'public URL head comparisons and',len(captures),'real archives')
if __name__=='__main__':main()
