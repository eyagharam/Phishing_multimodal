"""Emit probabilities only for release parity; never emits private capture identities."""
from pathlib import Path
import argparse,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--demo-directory',required=True);args=parser.parse_args()
    from src.app_inference import InferenceEngine
    from src.v2_inference import V2InferenceEngine
    from src.final_inference import FinalInferenceEngine
    result={}
    for version,factory in [('V1',InferenceEngine),('V2',V2InferenceEngine),('V3',FinalInferenceEngine)]:
        engine=factory();part={}
        for url in ['https://www.facebook.com/','https://www.google.com/']:
            prediction=engine.predict_url(url);part[url]={name:item['score'] for name,item in prediction['models'].items()}
        if version!='V3':
            for label in ['benign','phishing']:
                prediction=engine.predict_archive(Path(args.demo_directory)/(label+'.zip'),include_combinations=True)
                part[label]={name:item['score'] for name,item in {**prediction['models'],**prediction['combinations']}.items()}
        result[version]=part
    print(json.dumps(result,allow_nan=False))
if __name__=='__main__':main()
