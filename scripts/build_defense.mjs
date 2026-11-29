import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const HERE=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.resolve(HERE,'..'),OUT=path.join(ROOT,'presentation'),PREVIEW=path.join(ROOT,'artifacts/soutenance_readiness/deck/preview');
await fs.mkdir(PREVIEW,{recursive:true});
const data=JSON.parse(await fs.readFile(path.join(ROOT,'presentation/source/deck_data.json'),'utf8'));
const specs=JSON.parse(await fs.readFile(path.join(ROOT,'presentation/source/slide_spec.json'),'utf8'));
const models=Object.fromEntries(data.models.map(r=>[r.model,r]));
const ink='#10243C',teal='#149A91',muted='#52677C',paper='#F4F7FB';
const deck=Presentation.create({slideSize:{width:1280,height:720}}),inspect=[],charts=[];
function box(s,x,y,w,h,fill='#FFFFFF'){return s.shapes.add({geometry:'roundRect',position:{left:x,top:y,width:w,height:h},fill,line:{fill,width:0}});}
function txt(s,no,role,copy,x,y,w,h,size=24,color=ink,bold=false){
 const b=s.shapes.add({geometry:'rect',position:{left:x,top:y,width:w,height:h},fill:'#FFFFFF00',line:{fill:'#FFFFFF00',width:0}});
 b.text=copy;b.text.typeface='Segoe UI';b.text.fontSize=size;b.text.color=color;b.text.bold=bold;b.text.insets={left:0,right:0,top:0,bottom:0};
 inspect.push({kind:'textbox',slide:no,role,text:copy,textChars:copy.length,textLines:copy.split('\n').length,bbox:{left:x,top:y,width:w,height:h}});return b;
}
function base(d){
 const s=deck.slides.add();s.background.fill=paper;
 txt(s,d.number,'kicker','PHISHARK2026  /  SOUTENANCE',64,20,900,25,13,teal,true);
 txt(s,d.number,'title',d.title,64,62,1150,90,37,ink,true);
 txt(s,d.number,'subtitle',d.subtitle.replace('prévalence49','prévalence 49').replace('49 53%','49,53 %'),64,158,1140,54,21,muted);
 txt(s,d.number,'footer','V1 conservée · V2 exécutée · validation scientifique partielle',64,681,1080,22,12,d.kind==='cover'?'#A8DFD8':muted);
 txt(s,d.number,'page',String(d.number).padStart(2,'0')+' / '+specs.length,1150,681,70,22,12,d.kind==='cover'?'#A8DFD8':muted);
 s.speakerNotes.setText(d.notes+'\nSource : reports/v2, expérience '+data.v2_experiment+'. Historique commun V2 : '+data.common_n+' scans ; tests externes URL indiqués séparément.');return s;
}
function cards(s,d,points=d.points){
 const count=points.length,cols=count===4?2:3,rows=Math.ceil(count/cols),gap=24,w=(1152-gap*(cols-1))/cols,h=rows===2?168:264;
 points.forEach((copy,i)=>{const x=64+i%cols*(w+gap),y=236+Math.floor(i/cols)*(h+24);box(s,x,y,w,h);txt(s,d.number,'card-number',String(i+1).padStart(2,'0'),x+22,y+18,w-44,35,19,teal,true);txt(s,d.number,'card',copy,x+22,y+65,w-44,h-78,24,ink,true);});
}
function takeaway(s,d,copy){box(s,64,604,1152,54,'#DFEFED');txt(s,d.number,'takeaway',copy,84,618,1112,35,19,ink,true);}
function chart(s,d,categories,series,{w=1140,h=365,legend=true}={}){
 box(s,70,223,w,h);const c=s.charts.add('bar');c.position={left:82,top:231,width:w-24,height:h-16};
 c.categories=categories;c.barOptions.direction='column';c.barOptions.grouping='clustered';c.hasLegend=legend;c.legend.position='bottom';
 for(const st of [c.legend.textStyle,c.titleTextStyle,c.xAxis.textStyle,c.yAxis.textStyle,c.dataLabels.textStyle]){st.typeface='Segoe UI';st.fontSize=15;}
 c.dataLabels.showValue=d.kind==='tradeoff';c.dataLabels.position='outEnd';c.plotAreaFill='#FFFFFF';
 c.yAxis.numberFormatCode=d.kind==='tradeoff'?'0.00':'0.0000';c.yAxis.min=0;c.yAxis.max=d.kind==='tradeoff'?100:d.kind==='bigdata'?Math.ceil(Math.max(...data.benchmark.map(r=>r.seconds_median))*1.15):1;
 c.yAxis.title=d.kind==='tradeoff'?'Pourcentage (%)':d.kind==='bigdata'?'Temps (s)':'Average precision';
 series.forEach((r,i)=>{let a=c.series.add(r.name);a.values=r.values;a.categories=categories;a.fill=r.color??[teal,ink,'#7F8FA9'][i%3];});charts.push({slide:d.number,categories,series});
}
for(const d of specs){const s=base(d),no=d.number;
 if(d.kind==='cover'){
  s.background.fill=ink;box(s,0,0,1280,215,ink);
  txt(s,no,'cover-kicker','PROJET DATA SCIENCE  /  CRISP-DM',80,66,1100,35,17,'#A8DFD8',true);
  txt(s,no,'cover-title','PhiShark2026',76,240,1120,100,74,'#FFFFFF',true);
  txt(s,no,'cover-subtitle','Détection multimodale du phishing',80,354,1100,64,35,'#A8DFD8');
  txt(s,no,'cover-message','Complémentarité des preuves. Compromis entre erreurs. Limites explicites.',80,443,1060,84,25,'#FFFFFF');
  txt(s,no,'authors','Eya Gharam & Jihed Zouaghi  ·  TEK_UP University  ·  2026–2027',80,545,1120,34,20,'#A8DFD8');
  txt(s,no,'cover-footer','4 modalités   ·   28 configurations   ·   FULL exécuté',80,588,1100,54,25,'#FFFFFF',true);
 }else if(d.kind==='central_chart'){
  chart(s,d,['URL','HTML','Image','Technique','M1','M2'],[{name:'Average precision',values:['U1','U2','U3','U4','M1','M2'].map(n=>+models[n].AP.toFixed(4))}],{legend:false});
  takeaway(s,d,data.takeaways.central);
 }else if(d.kind==='combo_chart'){
  const subsets=['URL+HTML','URL+HTML+TECH','URL+HTML+IMAGE+TECH'];chart(s,d,['URL + HTML','URL + HTML + TECH','Quatre modalités'],['LATE','LINEAR_EMBED'].map((method,i)=>({name:i?'Embeddings + logistique':'Moyenne',values:subsets.map(v=>+models[method+'__'+v].AP.toFixed(4))})));
  takeaway(s,d,data.takeaways.combo);
 }else if(d.kind==='tradeoff'){
  chart(s,d,['M1 · moyenne','M2 · embeddings'],[{name:'Rappel phishing (%)',values:['M1','M2'].map(v=>+(models[v].recall*100).toFixed(2)),color:teal},{name:'FPR (%)',values:['M1','M2'].map(v=>+(models[v].FPR*100).toFixed(2)),color:'#C68A42'}]);
  takeaway(s,d,data.takeaways.tradeoff);
 }else if(d.kind==='external_chart'){
  chart(s,d,['UCI967','PhreshPhish'],[{name:'URL V1',values:['UCI967','PhreshPhish'].map(v=>+data.external.find(r=>r.dataset===v&&r.model==='U1_V1').AP.toFixed(4)),color:ink},{name:'URL V2 · TF-IDF',values:['UCI967','PhreshPhish'].map(v=>+data.external.find(r=>r.dataset===v&&r.model!=='U1_V1').AP.toFixed(4)),color:teal}]);
  takeaway(s,d,data.takeaways.external);
 }else if(d.kind==='bigdata'){
  const maximal=data.benchmark.filter(r=>r.n===67501);chart(s,d,['A · un fichier','B · partitionné'],['pandas_pyarrow','spark_local'].map(engine=>({name:engine==='spark_local'?'Spark local (s)':'pandas (s)',values:['A_unpartitioned','B_partitioned'].map(v=>+maximal.find(r=>r.scenario===v && r.engine===engine).seconds_median.toFixed(4))})),{w:748,h:350,legend:true});
  box(s,850,225,366,350,'#FBEDDA');txt(s,no,'resource','SPARK LOCAL\nCOMPARAISON RÉUSSIE',874,255,318,108,24,'#B77423',true);txt(s,no,'resource-detail','48 mesures appariées\nJVM mesurée séparément\nUn CPU · aucun cluster',874,382,310,140,22,ink);
  takeaway(s,d,'Lecture, contrôles, écriture et relecture · 67 501 lignes au maximum · caches OS non contrôlés.');
 }else if(d.kind==='dataset'){
  cards(s,d,['67 502 scans\n67 501 admissibles','34 115 bénins\n33 387 phishing',data.common_n+' scans communs V2\nHistorique diagnostique']);takeaway(s,d,'Biais majeur : source et classe parfaitement associées dans le CSV.');
 }else if(d.kind==='crisp'){
  d.points.forEach((t,i)=>{const x=64+i%3*396,y=235+Math.floor(i/3)*174;box(s,x,y,360,148);txt(s,no,'phase',`${i+1}. ${t}`,x+22,y+33,316,90,25,ink,true);});
 }else if(d.kind==='pipeline'){
  d.points.forEach((copy,i)=>{const x=64+i*294;box(s,x,260,267,244);txt(s,no,'step',String(i+1),x+20,280,220,44,25,teal,true);txt(s,no,'pipeline',copy,x+20,345,225,140,24,ink,true);if(i<3)s.shapes.add({geometry:'rightArrow',position:{left:x+270,top:360,width:22,height:30},fill:teal,line:{width:0,fill:teal}});});takeaway(s,d,'Vocabulaires sur train seulement · fusion sur train_fusion · seuils sur calibration.');
 }else if(d.kind==='fusion'){
  ['M1 · fusion tardive','M2 · fusion intermédiaire'].forEach((t,i)=>{const x=64+i*588;box(s,x,235,564,260);txt(s,no,'fusion-title',t,x+24,265,510,55,29,teal,true);txt(s,no,'fusion-description',i?'128 valeurs d’embeddings\n+ 4 masques de présence\n→ MLP appris sur train_fusion':'4 probabilités disponibles\n→ moyenne renormalisée\n→ aucun poids appris',x+24,340,510,130,25,ink);});takeaway(s,d,'11 sous-ensembles × 2 méthodes : LATE et LINEAR_EMBED.');
 }else if(d.kind==='demo'){
  cards(s,d);takeaway(s,d,'Démonstration enregistrée : ce scan appartient au test ; ce n’est pas un nouveau lot.');
 }else if(d.kind==='limits'){
  cards(s,d);takeaway(s,d,'Deux fenêtres qui se chevauchent · dates natives à clarifier · RQ2 reste partielle.');
 }else cards(s,d);
}
await (await PresentationFile.exportPptx(deck)).save(path.join(OUT,'PHISHARK2026_SOUTENANCE.pptx'));
await fs.writeFile(path.join(PREVIEW,'../inspect.ndjson'),inspect.map(v=>JSON.stringify(v)).join('\n'));
await fs.writeFile(path.join(PREVIEW,'../native_chart_data.json'),JSON.stringify(charts,null,2));
let rendered=0;for(const [i,s] of deck.slides.items.entries()){
 const blob=await deck.export({slide:s,format:'png',scale:1});await fs.writeFile(path.join(PREVIEW,`slide-${String(i+1).padStart(2,'0')}.png`),new Uint8Array(await blob.arrayBuffer()));rendered++;console.log('Rendered',rendered,'/',specs.length);
}
await fs.writeFile(path.join(PREVIEW,'../render_status.json'),JSON.stringify({slides:deck.slides.count,rendered,nativeCharts:charts.length,textObjects:inspect.length,loop:1},null,2));
console.log('PPTX ready');
