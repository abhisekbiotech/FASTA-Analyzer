import io,os,re,urllib.request,urllib.parse
from django.shortcuts import render
from django.http import HttpResponse
from Bio import SeqIO
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.graphics.shapes import Drawing,Rect,String
from xml.sax.saxutils import escape
LIMIT=5000000
COLORS=['#0d9488','#e9a23b','#477ee5','#9063ce','#8796a5']
def analyze(raw):
    raw=raw.strip()
    if not raw.startswith('>'): raw='>Manual sequence\n'+raw
    records=SeqIO.parse(io.StringIO(raw),'fasta')
    rec=next(records,None)
    if rec is None or next(records,None) is not None: raise ValueError('Provide exactly one FASTA record.')
    seq=str(rec.seq).upper(); n=len(seq)
    if not n or n>LIMIT or not re.fullmatch('[ACGTURYSWKMBDHVN]+',seq): raise ValueError('Use 1 to 5 million valid IUPAC nucleotide symbols.')
    counts=[seq.count(b) for b in 'ATGC']; counts.append(n-sum(counts))
    rows=[dict(base=b,count=c,pct=100*c/n,color=k) for b,c,k in zip(['A','T','G','C','Other'],counts,COLORS)]
    return dict(description=rec.description,length=n,gc=100*(counts[2]+counts[3])/n,at=100*(counts[0]+counts[1])/n,other=counts[4],rows=rows,fasta=rec.format('fasta'))
def fetch(acc):
    if not re.fullmatch(r'[A-Za-z0-9_]{1,40}(\.[0-9]{1,8})?',acc): raise ValueError('Enter a valid single nucleotide accession.')
    params=dict(db='nuccore',id=acc,rettype='fasta',retmode='text',tool='fasta_analyzer')
    if os.getenv('NCBI_EMAIL'): params['email']=os.environ['NCBI_EMAIL']
    url='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?'+urllib.parse.urlencode(params)
    with urllib.request.urlopen(url,timeout=25) as response: data=response.read(11000000)
    raw=data.decode('utf-8')
    if not raw.startswith('>'): raise ValueError('NCBI did not return a FASTA record.')
    return raw

def pdf(r):
    buf=io.BytesIO(); styles=getSampleStyleSheet(); doc=SimpleDocTemplate(buf,title='FASTA Analyzer report',author='Dr. Abhisek Dasgupta')
    story=[Paragraph('FASTA Analyzer | Analysis report',styles['Title']),Paragraph(escape(r['description'][:1000]),styles['BodyText']),Spacer(1,15),Paragraph(f"Length: {r['length']:,} nt | GC: {r['gc']:.2f}% | AT: {r['at']:.2f}%",styles['Heading2'])]
    t=Table([['Base','Count','Percent']]+[[x['base'],str(x['count']),f"{x['pct']:.2f}%"] for x in r['rows']],colWidths=[120,120,120]); t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#12354b')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.whitesmoke,colors.white]),('BOTTOMPADDING',(0,0),(-1,-1),9)])); story += [t,Spacer(1,20)]
    d=Drawing(400,150)
    for i,x in enumerate(r['rows']):
        y=125-i*26; d.add(String(0,y+3,x['base'],fontSize=10)); d.add(Rect(45,y,2.8*x['pct'],14,fillColor=colors.HexColor(x['color']),strokeColor=None)); d.add(String(335,y+3,f"{x['pct']:.2f}%",fontSize=10))
    story += [d,Paragraph('Percentages use total sequence length. Other includes U and ambiguous symbols. FASTA headers are excluded.',styles['BodyText']),Spacer(1,20),Paragraph('Developed by Dr. Abhisek Dasgupta',styles['Heading3'])]; doc.build(story); return buf.getvalue()
def home(request):
    ctx={}
    if request.method=='POST':
        acc=request.POST.get('accession','').strip(); raw=request.POST.get('fasta','').strip(); action=request.POST.get('action','analyze'); ctx.update(accession=acc,manual=raw if action=='analyze' else '')
        try:
            r=analyze(raw or fetch(acc)); ctx['result']=r
            if action=='pdf': return HttpResponse(pdf(r),content_type='application/pdf',headers={'Content-Disposition':'attachment; filename="FASTA-analysis.pdf"'})
            if action=='fasta': return HttpResponse(r['fasta'],content_type='text/plain',headers={'Content-Disposition':'attachment; filename="sequence.fasta"'})
        except ValueError as e: ctx['error']=str(e)
        except Exception: ctx['error']='Unable to retrieve or process the sequence. Check your accession and internet connection, or paste FASTA manually.'
    return render(request,'index.html',ctx)
