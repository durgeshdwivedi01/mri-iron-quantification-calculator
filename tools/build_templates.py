"""Builds the fillable report templates. Usage: python tools/build_templates.py outdir"""
import sys,glob
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor as H,white,black
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph,Table
from reportlab.lib.styles import ParagraphStyle as PS
D=glob.glob('/usr/share/fonts/**/LiberationSans-Regular.ttf',recursive=True)[0]
pdfmetrics.registerFont(TTFont('R',D));pdfmetrics.registerFont(TTFont('B',D.replace('Regular','Bold')));pdfmetrics.registerFontFamily('R',normal='R',bold='B',italic='R',boldItalic='B')
W,HT=A4;L=48;RR=W-48;DEEP=H('#12343b');SOFT=H('#56626a');LINE=H('#d9dfe2');FILL=H('#f3f6f7')
P=lambda s=10,c=black,l=None,**k:PS('x',fontName='R',fontSize=s,leading=l or s*1.35,textColor=c,**k)
def para(c,t,x,y,w,st): p=Paragraph(t,st);_,h=p.wrap(w,900);p.drawOn(c,x,y-h);return y-h
def build(path,liver):
    organ='Liver' if liver else 'Heart';c=canvas.Canvas(path,pagesize=A4);c.setTitle(f'{organ} iron MRI report template');c.setAuthor('Durgesh K. Dwivedi');c.setSubject('Fillable template for research and educational use');f=c.acroForm
    tf=lambda n,x,y,w,h=18,tip='',multi=False,mx=200:f.textfield(name=n,tooltip=tip or n,x=x,y=y,width=w,height=h,fontName='Helvetica',fontSize=10,borderWidth=.6,borderColor=H('#a9b7bd'),fillColor=FILL,textColor=black,fieldFlags='multiline' if multi else '',maxlen=mx,forceBorder=True)
    def head(sub):
        c.setFillColor(DEEP);c.rect(0,HT-58,W,58,stroke=0,fill=1);c.setFillColor(white);c.setFont('B',18);c.drawString(L,HT-30,f'{organ} iron MRI report');c.setFont('R',9.5);c.drawString(L,HT-46,sub)
    def foot(n):
        c.setStrokeColor(LINE);c.line(L,40,RR,40);c.setFillColor(SOFT);c.setFont('R',7);c.drawString(L,28,'For research and educational purposes only. This calculator is not a clinically validated medical device. Results require independent professional verification.');c.drawString(L,17,'FerroQuant Bharat, version 3.2. Template by Durgesh K. Dwivedi.');c.drawRightString(RR,17,f'Page {n} of 2')
    head('Full report template. Fill in on screen, then save or print.')
    y=HT-76;c.setFillColor(black)
    def label(t,x,y): para(c,t,x,y+13,170,P(9.5,SOFT))
    def row2(a,na,b,nb):
        nonlocal y
        y-=20;c.setFont('R',9.5);c.setFillColor(SOFT);c.drawString(L,y+5,a);tf(na,L+92,y,150,tip=a);c.setFillColor(SOFT);c.setFont('R',9.5);c.drawString(L+258,y+5,b);tf(nb,L+350,y,RR-L-350,tip=b);y-=5
    row2('Institution','institution','Report date','report_date');row2('Name or code','study_code','Examination date','exam_date');row2('Age and sex','age_sex','Referred by','referrer')
    def title(t):
        nonlocal y
        y-=19;c.setFillColor(DEEP);c.setFont('B',11.5);c.drawString(L,y,t);y-=5
    def row(lab,name,tip='',w=None,after='',choice=None):
        nonlocal y
        y-=20;label(lab,L,y);x=L+190;w=w or RR-x
        if choice:f.choice(name=name,tooltip=tip or name,value=choice[0],options=choice,x=x,y=y,width=w,height=18,fontName='Helvetica',fontSize=10,borderWidth=.6,borderColor=H('#a9b7bd'),fillColor=FILL,textColor=black,forceBorder=True)
        else:tf(name,x,y,w,tip=tip or name)
        if after:para(c,after,x+w+7,y+14.5,RR-x-w-7,P(9.5))
        y-=4
    title('Scan');row('Field strength','field',choice=['Select','1.5 T','3.0 T','2.89 T'],w=110);row('Sequence','sequence');row('First TE, spacing, echoes','echoes');row('Slices and ROIs averaged' if liver else 'ROI','rois')
    title('Image check')
    Q=['Liver between the vessels is clearly visible on the first two echoes','ROIs avoid vessels, bile ducts, lesions and the liver edge','No important motion, ghosting or scaling change'] if liver else ['Septum is clearly visible on the first two echoes','ROI stays inside the septum, clear of blood and fat','No important motion or ghosting across the septum']
    for i,q in enumerate(Q):
        y-=16;f.checkbox(name=f'check{i+1}',tooltip=q,x=L,y=y,size=12,borderWidth=.8,borderColor=H('#56626a'),fillColor=white,buttonStyle='check',forceBorder=True);c.setFillColor(black);c.setFont('R',9.5);c.drawString(L+19,y+2.5,q)
    y-=3
    if liver:row('Muscle signal, first echo','muscle',w=110,after='required for Normal or Borderline')
    title('Result');row('Measured T2*','t2',w=110,after='ms');row('Measured R2*','r2',w=110,after='s<super size=6.5>-1</super>')
    if liver:row('Estimated liver iron (LIC)','lic',w=110,after='mg Fe/g dry tissue');row('Plausible range','range',w=110,after='mg Fe/g dry tissue');row('Calibration and method','calibration')
    else:row('Estimated heart iron (MIC)','mic',w=110,after='mg Fe/g dry tissue (an estimate at 3 T)');row('Calibration and method','calibration')
    row('Iron overload grade','grade',choice=['Select','Normal','Borderline','Mild overload','Moderate overload','Severe overload','Indeterminate: no grade given'] if liver else ['Select','Normal','Iron overload','Severe iron overload','Indeterminate: no grade given'],w=200)
    title('Impression');y-=88;tf('impression',L,y,RR-L,88,'Impression',True,900)
    title('Limitations');hh=70;y-=hh;tf('limitations',L,y,RR-L,hh,'Limitations',True,700)
    y-=26;c.setFont('R',9.5);c.setFillColor(SOFT);c.drawString(L,y+5,'Reported by');tf('reported_by',L+92,y,190,tip='Reported by');c.setFont('R',9.5);c.setFillColor(SOFT);c.drawString(L+298,y+5,'Signature');c.setStrokeColor(SOFT);c.line(L+350,y+2,RR,y+2);print(path,'bottom',round(y));assert y>46
    foot(1);c.showPage()
    head('Suggested wording and reference values');y=HT-80
    y=para(c,'Copy the sentence that fits into <b>Impression</b> and replace the brackets.',L,y,RR-L,P(10.5))-10
    X=[('Normal','Liver iron is within the normal range (estimated LIC about [value] mg/g dry weight).'),('Borderline','Borderline liver iron, slightly above the normal range (estimated LIC about [value] mg/g dry weight).'),('Mild','Mild liver iron overload (estimated LIC about [value] mg/g dry weight).'),('Moderate','Moderate liver iron overload (estimated LIC about [value] mg/g dry weight).'),('Severe','Severe liver iron overload (estimated LIC about [value] mg/g dry weight).')] if liver else [('Normal','No MRI evidence of myocardial iron overload (septal T2* [value] ms).'),('Iron overload','Myocardial iron overload (septal T2* [value] ms).'),('Severe','Severe myocardial iron overload (septal T2* [value] ms). Prompt clinical review is advised.')]
    X+=[('Uncertain grade','Add: The plausible range runs from [lower grade] to [upper grade], so the grade is uncertain.'),('Indeterminate',('Liver' if liver else 'Myocardial')+' iron could not be quantified reliably, and no severity grade is given. [Reason]. Rapid signal loss can itself be a sign of high iron, so this result must not be read as normal.')]
    def table(rows,cw,hd):
        nonlocal y
        t=Table([[Paragraph(f'<b>{q}</b>',P(9.5,SOFT)) for q in hd]]+[[Paragraph(str(q),P(10)) for q in r] for r in rows],colWidths=cw,style=[('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),.5,LINE),('LEFTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),6)]);_,h=t.wrap(RR-L,900);t.drawOn(c,L,y-h);y-=h
    table([(f'<b>{a}</b>',b) for a,b in X],[108,RR-L-108],['Grade','Suggested impression'])
    y-=8;title('Reference values');y-=4
    if liver:
        table([('Normal','&lt;1.8'),('Borderline','1.8 to &lt;3.2'),('Mild overload','3.2 to &lt;7'),('Moderate overload','7 to 15'),('Severe overload','&gt;15')],[160,RR-L-160],['Grade','LIC, mg Fe/g dry weight, any field strength'])
        y=para(c,'Source: ESGAR/SAR guidelines, Reeder et al. Radiology 2023;307(1):e221856. These are iron concentrations. Do not apply 1.5 T T2* cut-offs to 3 T values.',L,y-5,RR-L,P(8.5,SOFT))
    else:
        table([('Normal','&gt;20 ms','&gt;12 ms'),('Iron overload','10 to 20 ms','5.5 to 12 ms'),('Severe iron overload','&lt;10 ms','&lt;5.5 ms')],[160,150,RR-L-310],['Grade','T2* measured at 1.5 T','T2* measured at 3 T'])
        y=para(c,'Source: SCMR reference values, Kawel-Boehm et al. J Cardiovasc Magn Reson 2025;27(1):101853. Use the column for the scanner used. Do not convert first.',L,y-5,RR-L,P(8.5,SOFT))
    y-=8;title('Before you sign');y-=3
    N=['Never write "Normal" if signal was lost before the first echo. Use "Indeterminate".','For ROI signals, report Normal or Borderline only if the muscle signal was checked.','Name the calibration, and keep the same one at follow-up.','Large or bright vessels in an ROI can hide severe iron. Look at the first echo.','Use a study code, not a patient name, when a report leaves your hospital system.'] if liver else ['Never write "Normal" if the septum was not clearly visible on the first two echoes. Use "Indeterminate".','Grade on T2* measured at the scanner\'s own field strength.','Heart iron (MIC) at 3 T is an estimate. No human tissue calibration exists at 3 T.','Use a study code, not a patient name, when a report leaves your hospital system.']
    for n in N:c.setFillColor(DEEP);c.circle(L+4,y-8,1.6,stroke=0,fill=1);y=para(c,n,L+14,y-1,RR-L-14,P(10))-3
    if liver:y=para(c,'<b>LIC</b> liver iron concentration. <b>ROI</b> region of interest. <b>TE</b> echo time.',L,y-6,RR-L,P(8.5,SOFT))
    print('page 2 bottom',round(y));assert y>46;foot(2);c.save()
def short(path,liver):
    """One page, same layout as the short report on the website."""
    O='LIVER' if liver else 'HEART';c=canvas.Canvas(path,pagesize=A4);c.setTitle(f'MRI {O.lower()} iron quantification, short report');c.setAuthor('Durgesh K. Dwivedi');f=c.acroForm;y=HT-50
    def tf(n,x,y,w,h=18,v='',multi=False):
        if multi and v:v='\n'.join(simpleSplit(v,'Helvetica',10,w-12))
        f.textfield(name=n,tooltip=n.replace('_',' '),value=v,x=x,y=y,width=w,height=h,fontName='Helvetica',fontSize=10,borderWidth=.6,borderColor=H('#a9b7bd'),fillColor=FILL,textColor=black,fieldFlags='multiline' if multi else '',maxlen=900,forceBorder=True)
    def ch(n,x,y,w,o):f.choice(name=n,tooltip=n.replace('_',' '),value=o[0],options=o,x=x,y=y,width=w,height=18,fontName='Helvetica',fontSize=10,borderWidth=.6,borderColor=H('#a9b7bd'),fillColor=FILL,textColor=black,forceBorder=True)
    def lab(t,x=L):c.setFillColor(black);c.setFont('R',10);c.drawString(x,y+5,t)
    def h(t):
        nonlocal y
        y-=24;c.setFillColor(DEEP);c.setFont('B',11.5);c.drawString(L,y,t);y-=5
    c.setFillColor(DEEP);c.setFont('B',16);c.drawString(L,y,f'MRI {O} IRON QUANTIFICATION');c.setFont('R',10);c.drawRightString(RR-72,y+1,'Field strength');ch('field_strength',RR-62,y-5,62,['3 T','2.89 T','1.5 T']);y-=10
    X=L+190
    for t,n in [('Patient or study code','patient'),('Examination date','exam_date'),('MRI system','scanner')]:y-=23;lab(t);tf(n,X,y,RR-X)
    h('Technique');y-=66;org='Hepatic' if liver else 'Myocardial';roi='three hepatic parenchymal regions' if liver else 'one septal region'
    tf('technique',L,y,RR-L,66,f'{org} iron quantification was performed on a 3.0 Tesla MRI system using a multi-echo gradient-echo sequence. Quantitative analysis used {roi} of interest across ___ echoes, with monoexponential signal-decay fitting.',True)
    h('Quantitative findings');n0='Mean hepatic' if liver else 'Septal'
    for t,n,u in [(n0+' T2*','t2','ms'),(n0+' R2*','r2','s<super size=6.5>-1</super>'),('Estimated liver iron (LIC)','lic','mg Fe/g dry liver weight') if liver else ('Estimated heart iron (MIC)','mic','mg Fe/g dry heart weight')]:
        y-=23;lab(t);tf(n,X,y,110);para(c,u,X+118,y+15,190,P(10))
    y-=23;lab('Iron grade');ch('grade',X,y,190,['Select','Normal','Borderline','Mild overload','Moderate overload','Severe overload','Indeterminate: no grade given'] if liver else ['Select','Normal','Iron overload','Severe iron overload','Indeterminate: no grade given'])
    R=[['LIC, mg Fe/g dry','Normal','Borderline','Mild','Moderate','Severe'],['Reference range','<1.8','1.8 to <3.2','3.2 to <7','7 to 15','>15']] if liver else [['Septal T2*','Normal','Iron overload','Severe'],['At 3T','>12 ms','5.5 to 12 ms','<5.5 ms'],['At 1.5T','>20 ms','10 to 20 ms','<10 ms']]
    C=['#2f9e77','#a3b03a','#e09b2d','#cc6a2c','#97291f'] if liver else ['#2f9e77','#cc6a2c','#97291f'];n=len(C);t=Table(R,colWidths=[110]+[(RR-L-110)/n]*n,style=[('FONT',(0,0),(-1,-1),'R',9.5),('FONT',(0,0),(-1,0),'B',9.5),('ALIGN',(1,0),(-1,-1),'CENTER'),('GRID',(0,0),(-1,-1),.5,LINE)]+[('LINEABOVE',(i+1,0),(i+1,0),3,H(k)) for i,k in enumerate(C)]);_,hh=t.wrap(RR-L,300);y-=12+hh;t.drawOn(c,L,y)
    y-=26;lab('Fitting quality');tf('fitting_quality',X,y,RR-X)
    h('Impression');y-=62;tf('impression',L,y,RR-L,62,'',True)
    h('Limitations');y-=36;tf('limitations',L,y,RR-L,36,'',True)
    h('Methodology');y-=34;tf('methodology',L,y,RR-L,34,('LIC estimated using the Garbowski calibration with Storey field-strength conversion.' if liver else 'MIC estimated using the Carpenter calibration with Storey field-strength conversion. The grade uses the measured T2*, not MIC.'),True)
    y-=30;lab('Reporting radiologist');tf('radiologist',L+120,y,170);lab('Signature',L+305);c.setStrokeColor(SOFT);c.line(L+356,y+2,RR,y+2)
    y=para(c,('Reference: ESGAR/SAR 2023.' if liver else 'Reference: SCMR 2025.')+' If signal was lost before the first echo, choose Indeterminate, never Normal. Edit the prefilled text to match the scan. For research and educational purposes only. This calculator is not a clinically validated medical device. Results require independent professional verification. FerroQuant Bharat, version 3.2. Template by Durgesh K. Dwivedi.',L,y-9,RR-L,P(8.5,SOFT));print(path,round(y));assert y>24;c.save()
if __name__=='__main__':
    o=sys.argv[1]
    for n,l in (('Liver',True),('Heart',False)):build(f'{o}/{n}_iron_full_report.pdf',l);short(f'{o}/{n}_iron_short_report.pdf',l)
