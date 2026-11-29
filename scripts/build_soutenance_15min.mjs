import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
process.env.RUNTIME_NODE_MODULES??=path.resolve(path.dirname(process.execPath),'../node_modules');
const BUILD=path.join(ROOT,'artifacts/v3/soutenance',new Date().toISOString().replace(/[:.]/g,'-'));await fs.mkdir(BUILD,{recursive:true});
const source=JSON.parse(await fs.readFile(path.join(ROOT,'presentation/source/soutenance_15min.json'),'utf8'));
const models=Object.fromEntries(source.internal.map(r=>[r.model,r]));
const ink='#10243C',teal='#149A91',gray='#52677C',warm='#BD683E',paper='#F6F8FB';
const deck=Presentation.create({slideSize:{width:1280,height:720}}),inspect=[],charts=[];
function text(s,d,role,content,x,y,w,h,size=24,color=ink,bold=false){
 const t=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:'#FFFFFF00',line:{fill:'#FFFFFF00',width:0}});
 t.text=content;t.text.fontSize=size;t.text.color=color;t.text.bold=bold;t.text.insets={left:0,right:0,top:0,bottom:0};
 inspect.push({slide:d.number,role,text:content,bbox:{left:x,top:y,width:w,height:h}});return t;
}
function rect(s,x,y,w,h,fill){s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill,line:{fill,width:0}});}
function chart(s,d,categories,series){
 const c=s.charts.add('bar');c.position={left:70,top:227,width:1140,height:350};c.categories=categories;
 c.title=d.kind==='external_chart'?'Nouveau test URL : qualité du classement et erreurs':d.kind==='ablation_chart'?'Contribution des modalités selon la fusion':d.kind==='partner_chart'?'Modalités et stacking sur la cohorte P1':'Six modèles sur la même cohorte V2';c.titlePlacement='aboveChart';
 c.barOptions.direction='column';c.barOptions.grouping='clustered';c.hasLegend=series.length>1;c.legend.position='bottom';
 c.yAxis.min=0;c.yAxis.max=1;c.yAxis.numberFormatCode='0.00';c.plotAreaFill='#FFFFFF';c.yAxis.title=d.kind==='external_chart'?'AP ou taux':'Average precision';
 for(const st of [c.legend.textStyle,c.titleTextStyle,c.xAxis.textStyle,c.yAxis.textStyle,c.dataLabels.textStyle]){st.typeface='Calibri';st.fontSize=16;}
 series.forEach((r,i)=>{const a=c.series.add(r.name);a.values=r.values;a.categories=categories;a.fill=[teal,ink,warm][i%3];});
 charts.push({slide:d.number,categories,series});return c;
}
function conclusion(s,d,copy){rect(s,64,608,1152,48,'#DFEFED');text(s,d,'conclusion',copy,82,619,1110,32,19,ink,true);}
function lines(s,d,points,start=240,step=76){points.forEach((p,i)=>{rect(s,65,start+i*step+7,7,30,i%2?ink:teal);text(s,d,'point',p,94,start+i*step,1100,68,26,ink,i===0);});}
for(const d of source.slides){
 const s=deck.slides.add();s.background.fill=paper;
 if(d.kind==='cover'){
  s.background.fill=ink;rect(s,78,120,10,360,teal);
  text(s,d,'title','PhiShark2026',112,133,1050,100,76,'#FFFFFF',true);
  text(s,d,'subtitle','Détection multimodale du phishing',116,272,1040,110,44,'#D5F0EB',true);
  text(s,d,'scope','Démarche · contributions · expériences · limites',116,407,1030,55,27,'#FFFFFF');
  text(s,d,'authors','Eya Gharam & Jihed Zouaghi',116,522,1050,45,27,'#FFFFFF',true);
  text(s,d,'institution','TEK_UP University · 2026–2027',116,574,1040,36,22,'#D5F0EB');
  text(s,d,'time','15 minutes maximum, démonstration comprise',116,633,1040,35,19,'#D5F0EB');
 }else{
  text(s,d,'title',d.title,64,58,1152,100,37,ink,true);
  text(s,d,'subtitle',d.subtitle,65,165,1150,52,21,gray);
  if(d.kind==='data'){
   [['67 502','scans bruts'],['4','modalités'],['5','rôles distincts']].forEach((r,i)=>{text(s,d,'number',r[0],65+i*390,245,360,86,68,teal,true);text(s,d,'number-label',r[1],68+i*390,335,360,45,25,ink);});
   lines(s,d,['Une archive en quarantaine ; aucune correction automatique de label.','Biais critique : la source de collecte est parfaitement liée à la classe.'],425,76);
  }else if(d.kind==='protocol'){
   d.points.forEach((p,i)=>{const x=64+i*233;rect(s,x,272,211,108,'#DFEFED');text(s,d,'role',p,x+16,304,180,65,25,ink,true);if(i<4)s.shapes.add({geometry:'rightArrow',position:{left:x+215,top:313,width:16,height:24},fill:teal,line:{fill:teal,width:0}});});
   lines(s,d,['Sites, locataires, contenus proches et collisions d’encodage regroupés.','1 653 paires vérifiées réunies ; zéro traversée contrôlée entre rôles.'],434,75);
  }else if(d.kind==='fusion'){
   text(s,d,'M1','M1',66,244,120,70,48,teal,true);text(s,d,'M1-description','Scores disponibles → moyenne renormalisée',208,254,990,72,30,ink,true);
   text(s,d,'M2','M2',66,370,120,70,48,teal,true);text(s,d,'M2-description','128 valeurs + 4 masques → MLP de fusion',208,381,990,72,30,ink,true);
   text(s,d,'ablation','6 paires + 4 triplets + 1 quadruplet × 2 méthodes',66,515,1140,55,28,ink);
   conclusion(s,d,'4 unimodaux + 2 fusions centrales + 22 variantes = 28 configurations principales.');
  }else if(d.kind==='central_chart'){
   chart(s,d,['URL','HTML','Image','Technique','M1','M2'],[{name:'AP V2',values:['U1','U2','U3','U4','M1','M2'].map(n=>+models[n].AP.toFixed(4))}]);
   conclusion(s,d,`M1 : AP ${models.M1.AP.toFixed(4)} · M2 : AP ${models.M2.AP.toFixed(4)} · comparaison interne diagnostique.`);
  }else if(d.kind==='ablation_chart'){
   chart(s,d,['URL + HTML','URL + HTML + TECH','Quatre modalités'],['LATE','LINEAR'].map((m,i)=>({name:i?'Embeddings + logistique':'Moyenne',values:['1_2','1_2_4','1_2_3_4'].map(k=>+models[m+'_'+k].AP.toFixed(4))})));
   conclusion(s,d,'La contribution d’une modalité dépend de sa qualité et de la méthode de fusion.');
  }else if(d.kind==='external_chart'){
   chart(s,d,['AP','Rappel','FPR'],source.external.map((r,i)=>({name:i?'URL V3 sélectionnée':'URL V2 gelée',values:[r.AP,r.recall,r.FPR].map(v=>+v.toFixed(4))})));
   conclusion(s,d,'V3 : 56 faux positifs évités, 361 phishing manqués en plus · Facebook reste un faux positif.');
  }else if(d.kind==='partner_chart'){
   const rows=source.partner.common_metrics.filter(r=>r.protocol==='P1_groupe');const map=Object.fromEntries(rows.map(r=>[r.model,r]));
   chart(s,d,['URL','HTML','Technique','Image CLIP','Stacking sans TEXT'],[{name:'AP P1',values:['URL','HTML','TECH','IMAGE','FUSION_STACK_NOTEXT'].map(n=>+map[n].AP.toFixed(4))}]);
   conclusion(s,d,`${map.URL.n} scans communs · CLIP gelé + têtes apprises · population distincte des CNN V2.`);
  }else if(d.kind==='scale'&&source.partner){
   const temporal=source.partner.common_metrics.find(r=>r.protocol==='P2_temporel'&&r.model==='FUSION_STACK_NOTEXT');
   text(s,d,'RQ2','RQ2 · Août, groupes nouveaux',66,250,550,80,30,teal,true);
   const detail=temporal?`AP ${temporal.AP.toFixed(4)}\nRappel ${(100*temporal.recall).toFixed(1)} % / FPR ${(100*temporal.FPR).toFixed(1)} %\nPériode et source changent ensemble`:'P2 non mesuré ou non faisable\nVoir les effectifs et sources du rapport';
   text(s,d,'RQ2-detail',detail,66,350,550,210,26);
   const timings=source.partner.rq3.filter(r=>r.fraction===0.5);const label={python_sequential:'Séquentiel',python_multiprocessing:'Multiprocessing',spark_local:'Spark local'};
   text(s,d,'RQ3','RQ3 · Extraction des archives',675,250,530,80,30,teal,true);
   text(s,d,'RQ3-detail',timings.map(r=>`${label[r.engine]} : ${r.secondes_moyennes.toFixed(1)} s`).join('\n'),675,350,530,210,26);
   conclusion(s,d,'Fraction 50 %, trois répétitions · JVM séparée · équivalence vérifiée sur un pilote de 16 scans.');
  }else if(d.kind==='scale'){
   text(s,d,'RQ2','RQ2 · Temporalité',66,250,550,55,31,teal,true);text(s,d,'RQ2-detail','3 modalités classiques\n2 calendriers · 2 graines\nQuatre réseaux futurs non validés',66,330,540,210,27);
   text(s,d,'RQ3','RQ3 · Spark local',675,250,530,55,31,teal,true);text(s,d,'RQ3-detail','48 mesures · relecture exacte\n0,524 s pandas / 2,246 s Spark\nJVM séparée · aucun cluster',675,330,530,210,27);
   conclusion(s,d,'Dates et fenêtres à clarifier · 67 501 lignes tabulaires · portée locale, pas distribuée.');
  }else if(d.kind==='demo'){
   lines(s,d,['1. Charger deux vraies captures locales : bénigne et phishing.','2. Montrer les modalités, les scores et les seuils M1/M2.','3. Afficher les combinaisons ; distinguer label et prédiction.','4. Montrer le faux positif Facebook sans changer le seuil.'],242,82);
   conclusion(s,d,'Secours : HTML autonome et résultats enregistrés, annoncés comme tels.');
  }else if(d.kind==='closing'){
   lines(s,d,d.points,245,83);conclusion(s,d,'Réalisation technique vérifiée ; validation scientifique encore partielle.');
  }else lines(s,d,d.points,242,82);
  text(s,d,'footer',`Source : rapport final · ${d.number} / 12`,65,679,1145,23,13,gray);
 }
 s.speakerNotes.setText(`Durée prévue : ${d.seconds} secondes.\n${d.notes}\nSources : reports/PHISHARK2026_RAPPORT_FINAL.pdf ; reports/v2/multimodal_historical_metrics.csv ; reports/v3/new_test_metrics.csv${source.partner?' ; reports/integration_binome/FINAL_SCIENTIFIC_SYNTHESIS.md':''}. Les chiffres sont arrondis pour la lecture.`);
}
const candidate=path.join(BUILD,'candidate.pptx');await (await PresentationFile.exportPptx(deck)).save(candidate);
const previews=path.join(BUILD,'preview');await fs.mkdir(previews,{recursive:true});
for(const [i,s] of deck.slides.items.entries()){const b=await deck.export({slide:s,format:'png',scale:1});await fs.writeFile(path.join(previews,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await b.arrayBuffer()));console.log('Rendered',i+1,'/ 12');}
await fs.writeFile(path.join(BUILD,'inspect.ndjson'),inspect.map(x=>JSON.stringify(x)).join('\n'));
await fs.writeFile(path.join(BUILD,'native_chart_data.json'),JSON.stringify(charts,null,2));
const SKILL='C:/Users/pc/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
const validated=path.join(BUILD,'validated','PHISHARK2026_SOUTENANCE.pptx');await fs.mkdir(path.dirname(validated),{recursive:true});
const result=await finalizePresentation({workspaceDir:ROOT,candidatePath:candidate,finalPath:validated,
 explicitTotalSlideCount:12,requiredNativeChartOwnerSlides:[7,8,9],
 materializeLiteralChartWorkbooks:true,
 pythonExecutable:'C:/Users/pc/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',
 integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit'],
 fontPolicy:{basis:'design',families:['Calibri']},verifyArtifactToolImport:true,receiptPath:path.join(BUILD,'validation.json')});
console.log(JSON.stringify(result));
if(process.argv.includes('--publish')){
 const canonical=path.join(ROOT,'presentation/PHISHARK2026_SOUTENANCE.pptx');
 try{await fs.copyFile(canonical,path.join(BUILD,'before_publish.pptx'));}catch(error){if(error.code!=='ENOENT')throw error;}
 await fs.copyFile(validated,canonical);
}
await fs.writeFile(path.join(BUILD,'render_status.json'),JSON.stringify({slides:12,rendered:12,nativeCharts:3,plannedSeconds:840,demoSeconds:120,maximumSeconds:900},null,2));
await fs.writeFile(path.join(ROOT,'artifacts/v3/soutenance/latest_build.json'),JSON.stringify({build:BUILD,validated,canonicalUpdated:process.argv.includes('--publish')},null,2));
console.log('FINAL_DEFENSE_READY',validated);
