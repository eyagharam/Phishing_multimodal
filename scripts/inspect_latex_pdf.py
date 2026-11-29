"""Render and inspect the compiled LaTeX PDF without altering the manuscript."""
from pathlib import Path
import json,re,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'artifacts/scientific_writing/pdf_tools'))
import pypdfium2 as pdfium
from PIL import Image,ImageDraw

def main():
    folder=ROOT/'artifacts/latex_build/render';folder.mkdir(parents=True,exist_ok=True)
    pdf=pdfium.PdfDocument(str(ROOT/'artifacts/latex_build/compiled/main.pdf'))
    thumbs=[];texts=[];outside=[];focus=[]
    for i in range(len(pdf)):
        page=pdf[i];w,h=page.get_size();tp=page.get_textpage();t=tp.get_text_range();texts.append(t)
        low=t.lower()
        interesting=any(word in low for word in ['négatives dans','qualité des captures','compromis exact','code producteur','politiques primary','matrices des 28'])
        bitmap=page.render(scale=.32);im=bitmap.to_pil().convert('RGB');im.thumbnail((208,285))
        tile=Image.new('RGB',(220,310),'#DDE3EA');tile.paste(im,((220-im.width)//2,19));ImageDraw.Draw(tile).text((7,3),f'Page {i+1}',fill='black');thumbs.append(tile)
        if interesting or i in [0,4,len(pdf)-1]:
            full=page.render(scale=1.25).to_pil();full.save(folder/f'page_{i+1:02d}.png');focus.append(i+1)
        for j in range(tp.count_chars()):
            if not tp.get_text_range(j,1).strip():continue
            x0,y0,x1,y1=tp.get_charbox(j)
            if x0 < -1 or y0 < -1 or x1>w+1 or y1>h+1:
                outside.append(dict(page=i+1,char=tp.get_text_range(j,1),box=[x0,y0,x1,y1]));break
        tp.close();bitmap.close();page.close()
    for start in range(0,len(thumbs),28):
        sheet=Image.new('RGB',(7*220,4*310),'white')
        for j,tile in enumerate(thumbs[start:start+28]):sheet.paste(tile,((j%7)*220,(j//7)*310))
        sheet.save(folder/f'contact_{start//28+1}.png')
    status=dict(pages=len(pdf),text_characters=sum(map(len,texts)),pages_with_text_outside_physical_page=outside,focus_pages=focus,empty_pages=[i+1 for i,t in enumerate(texts) if len(t.strip())<30])
    (ROOT/'artifacts/latex_build/pdf_text.json').write_text(json.dumps(texts,ensure_ascii=False),encoding='utf8')
    (ROOT/'artifacts/latex_build/layout.json').write_text(json.dumps(status,indent=2,ensure_ascii=False),encoding='utf8')
    print(json.dumps(status,ensure_ascii=False))

if __name__=='__main__':main()
