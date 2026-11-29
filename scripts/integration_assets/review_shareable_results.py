"""Inspect aggregate exports and serialized model strings before preparing any share."""
from pathlib import Path
import argparse,hashlib,ipaddress,json,re,sys,zipfile,subprocess,importlib.metadata
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT))
import pandas as pd
import numpy as np
_VERSION_MARKERS=None
def private_ip_tokens(text):
    global _VERSION_MARKERS
    if _VERSION_MARKERS is None:
        _VERSION_MARKERS=set()
        for distribution in importlib.metadata.distributions():
            name=distribution.metadata.get('Name','');version=distribution.version
            for spelling in {name,name.lower(),name.replace('-','_'),name.lower().replace('_','-')}:
                _VERSION_MARKERS.add(spelling+'=='+version)
    found=[];ignored_versions=0
    for match in re.finditer(r'\b\d{1,3}(?:\.\d{1,3}){3}\b',text):
        token=match.group(0);context=text[max(0,match.start()-120):match.end()]
        # Recognize a verified pip-freeze package==version token, rather than
        # treating py4j==0.10.9.9 as an individual private network address.
        if any(context.endswith(marker) for marker in _VERSION_MARKERS if marker.endswith('=='+token)):
            ignored_versions+=1;continue
        try:
            if not ipaddress.ip_address(token).is_global:found.append(token)
        except ValueError:pass
    return found,ignored_versions

def strings(value,seen=None):
    seen=set() if seen is None else seen
    if id(value) in seen:return []
    seen.add(id(value))
    if isinstance(value,str):return [value]
    if isinstance(value,dict):return [s for k,v in value.items() for item in (k,v) for s in strings(item,seen)]
    if isinstance(value,(tuple,list,set)):return [s for v in value for s in strings(v,seen)]
    if isinstance(value,np.ndarray) and value.dtype.kind in 'USO':return [s for v in value.ravel() for s in strings(v,seen)]
    if type(value).__module__.startswith(('sklearn','scipy','numpy')) and hasattr(value,'__dict__'):return strings(vars(value),seen)
    return []

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',required=True);parser.add_argument('--package',action='store_true');args=parser.parse_args()
    out=Path(args.out).resolve()
    from validate_completed_pack import validate
    validate(out)
    if out.name=='v2':
        manifest=json.loads((out/'models/bundle_manifest.json').read_text(encoding='utf8'))
        prior=json.loads((out/'inference_parity.json').read_text(encoding='utf8')) if (out/'inference_parity.json').exists() else {}
        if prior.get('status')!='PASS_TECHNICAL_PARITY' or prior.get('bundle_sha256')!=manifest['bundle_sha256'] or prior.get('inference_adapter_sha256')!=manifest.get('inference_adapter_sha256'):
            subprocess.run([sys.executable,str(ROOT/'scripts/integration/check_inference_parity.py'),'--phase','full'],cwd=ROOT,check=True)
        identity=json.loads((out/'experiment_identity.json').read_text(encoding='utf8'))
        prior=json.loads((out/'rq3_equivalence_pilot.json').read_text(encoding='utf8')) if (out/'rq3_equivalence_pilot.json').exists() else {}
        if prior.get('status')!='PASS_PILOT_EQUIVALENCE' or prior.get('experiment_signature')!=identity['signature']:
            subprocess.run([sys.executable,str(ROOT/'scripts/integration/check_rq3_equivalence.py'),'--out',str(out)],cwd=ROOT,check=True)
        prior=json.loads((out/'served_bundle_verification.json').read_text(encoding='utf8')) if (out/'served_bundle_verification.json').exists() else {}
        metrics_sha=hashlib.sha256((out/'metrics_all.csv').read_bytes()).hexdigest()
        if prior.get('status')!='PASS_SERVED_BUNDLE_MATCHES_P1' or prior.get('bundle_sha256')!=manifest['bundle_sha256'] or prior.get('metrics_sha256')!=metrics_sha or prior.get('inference_adapter_sha256')!=manifest.get('inference_adapter_sha256'):
            subprocess.run([sys.executable,str(ROOT/'scripts/integration/verify_served_bundle.py'),'--phase','full'],cwd=ROOT,check=True)
    meta=pd.read_csv(ROOT/'data/raw/phishark2026_public_metadata.csv',dtype={'scan_id':str})
    private_urls=set(meta.target_url.dropna().astype(str));private_ids=set(meta.scan_id)
    public=pd.read_csv(ROOT/'resources/sanity_urls.csv');known_urls=set(public.url)
    names={'metrics_all.csv','splits.csv','bootstrap_ap_differences.csv','conformal_abstention.csv','metrics_by_month.csv',
        'fusion_stack_weights.csv','feature_importance.csv','sanity_urls_v2.csv','sanity_urls_v2_summary.csv','rq3_benchmark.csv',
        'rq3_spark_status.json','extract_summary.json','extract_timing.csv','machine.json','status.json','experiment_identity.json',
        'RESUME.md','fig_precision_recall_P1.png','feature_columns.json','audited_gate.json','inference_parity.json','date_repair_receipt.json',
        'completed_validation.json','audited_partition_summary.csv','audited_source_class_counts.csv','audited_partition_sources.csv','audited_group_size_profile.json','rq3_equivalence_pilot.json',
        'paired_versions_metrics.csv','paired_versions_bootstrap.csv','paired_versions_provenance.json','audited_sources.json','REPRODUCIBILITY.md',
        'rq3_memory.csv','rq3_memory_scope.json','served_bundle_metrics.csv','served_bundle_verification.json','fig_served_bundle_common.png'}
    files=[p for p in out.iterdir() if p.is_file() and p.name in names]
    files += [p for p in (out/'models').glob('*') if p.name in ['phishark_v2_bundle.joblib','thresholds.json','bundle_manifest.json']]
    failures=[];records=[];version_tokens_ignored=0
    # Inspect private logs too, without ever including them in the shareable ZIP.
    logs=[p for p in (ROOT/'integration_execution').glob('*.log') if p.is_file()]+list(out.glob('*.log'))
    log_review=[]
    for file in files+logs:
        text=''
        if file.suffix=='.joblib':
            from seal_bundle import seal
            seal(out)
            import joblib
            text='\n'.join(strings(joblib.load(file)))
        elif file.suffix in ['.csv','.json','.md','.log']:
            raw=file.read_bytes()
            try:text=raw.decode('utf8')
            except UnicodeDecodeError:
                if file not in logs:raise
                # Native Windows/Java diagnostics may use an OEM code page.
                # Latin-1 is lossless here and preserves ASCII identifiers, URLs and secrets.
                text=raw.decode('utf-16') if raw.startswith((b'\xff\xfe',b'\xfe\xff')) else raw.decode('latin1')
        elif file.suffix=='.png':
            # Only the code-generated PR plot is allowed, never a screenshot artifact.
            if file.name not in ['fig_precision_recall_P1.png','fig_served_bundle_common.png']:failures.append(dict(file=file.name,kind='unapproved image'))
        urls=set(re.findall(r'https?://[^\s\"<>|,]+',text))
        leaked_urls=(urls&private_urls)-known_urls
        leaked_ids=[scan for scan in private_ids if scan in text]
        private_ips,ignored=private_ip_tokens(text);version_tokens_ignored+=ignored
        secrets=re.findall(r'\b(?:gh[pousr]_[A-Za-z0-9]{25,}|AKIA[A-Z0-9]{16}|sk-[A-Za-z0-9]{32,})\b',text)
        finding=dict(file=file.name,private_url_count=len(leaked_urls),private_id_count=len(leaked_ids),private_ip_count=len(private_ips),secret_pattern_count=len(secrets))
        if file in logs:
            log_review.append(finding)
            continue
        if leaked_urls or leaked_ids or private_ips or secrets:failures.append(finding)
        records.append(dict(file=file.relative_to(out).as_posix(),bytes=file.stat().st_size,sha256=hashlib.sha256(file.read_bytes()).hexdigest()))
    report=dict(status='PASS_SHARE_REVIEW' if not failures else 'BLOCKED_DATA',files=records,failures=failures,
        serialized_model_strings_inspected=True,raw_logs_excluded=True,raw_logs_inspected=log_review,raw_dataset_excluded=True,public_control_urls_explicitly_allowed=True)
    report['known_package_version_tokens_not_misclassified_as_IPs']=version_tokens_ignored
    (out/'share_review.json').write_text(json.dumps(report,indent=2),encoding='utf8')
    if args.package and not failures:
        target=ROOT/'integration_execution'/('shareable_'+out.name+'.zip')
        with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as package:
            for item in records:package.write(out/item['file'],item['file'])
            package.write(out/'share_review.json','share_review.json')
        report['archive']=str(target)
    print(json.dumps({k:v for k,v in report.items() if k!='files'}))
    if failures:raise SystemExit(1)
if __name__=='__main__':main()
