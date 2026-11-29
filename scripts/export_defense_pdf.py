"""Create the PDF from the latest validated slide renders, not a different layout."""
from pathlib import Path
import hashlib,json
from datetime import datetime, timezone
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader
ROOT=Path(__file__).resolve().parents[1]
def main():
    latest=json.loads((ROOT/'artifacts/v3/soutenance/latest_build.json').read_text(encoding='utf8'))
    build=Path(latest['build']);validated=Path(latest['validated']);canonical=ROOT/'presentation/PHISHARK2026_SOUTENANCE.pptx'
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    if sha(validated)!=sha(canonical):raise RuntimeError('La présentation courante diffère du dernier rendu validé.')
    images=sorted((build/'preview').glob('slide-*.png'))
    if len(images)!=12:raise RuntimeError('Les douze rendus sont requis.')
    candidate=build/'PHISHARK2026_SOUTENANCE.pdf'
    pdf=canvas.Canvas(str(candidate),pagesize=(960,540));pdf.setTitle('PhiShark2026 - Soutenance')
    for file in images:
        pdf.drawImage(ImageReader(str(file)),0,0,width=960,height=540);pdf.showPage()
    pdf.save()
    if len(PdfReader(candidate).pages)!=12:raise RuntimeError('Export PDF incomplet.')
    destination=ROOT/'presentation/PHISHARK2026_SOUTENANCE.pdf'
    if destination.exists():
        old=build/('previous_slides_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'.pdf');old.write_bytes(destination.read_bytes())
    destination.write_bytes(candidate.read_bytes())
    (ROOT/'reports/final/slides_pdf_proof.json').write_text(json.dumps(dict(status='PASS_RENDERED_PDF',pages=12,
        pptx_sha256=sha(canonical),pdf_sha256=sha(destination),render_kind='Raster PDF of the exact validated PNG slide previews'),indent=2),encoding='utf8')
    print('SLIDES_PDF_EXPORTED',len(images))
if __name__=='__main__':main()
