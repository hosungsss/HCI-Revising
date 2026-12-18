"""Publication figures 2–6: audited ledger, explicit PRISMA stages, grayscale 600 DPI.
Usage: python figures.py ledger.csv prisma.json output_dir
Review labels and statistical column names before applying to a different manuscript.
"""
import csv, json, argparse, os, random, math, collections
from pathlib import Path
from itertools import combinations
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from scipy.stats import fisher_exact

parser=argparse.ArgumentParser()
parser.add_argument('ledger',type=Path);parser.add_argument('prisma',type=Path);parser.add_argument('dest',type=Path)
a=parser.parse_args()
with a.ledger.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
ps=json.loads(a.prisma.read_text(encoding='utf-8-sig'))
a.dest.mkdir(parents=True,exist_ok=True)
N=len(rows)
freq=lambda key:collections.Counter(x[key] for x in rows)
G=[sum(r['evidence_group'].startswith(g+'_') for r in rows) for g in 'ABCD']
D=freq('db_source')
assert len({r['paper_id'] for r in rows})==N and sum(G)==N==sum(D[k] for k in ['PubMed','IEEE','ACM','Hand_AdjHCI'])
qkeys=['q1_design','q2_sample','q3_comparator','q4_objective','q5_clinical_ext','q6_reporting']
inds=['ind_tech','ind_subj_wl','ind_physio','ind_psych','ind_perf','ind_clin']
ilabel=['기술조건','주관부하','생리지표','심리경험','수행지표','임상결과']
assert all(int(x['total_6domain'])==sum(int(x[k]) for k in qkeys) for x in rows)
rng=random.Random(20261217)
# Font: Windows Malgun Gothic by default. Elsewhere set FIG_FONT and FIG_FONT_BOLD to a Korean font file
# (and FIG_FONT_INDEX for a .ttc collection, e.g. 1 for Noto Sans CJK KR).
_reg=os.environ.get('FIG_FONT'); _bold=os.environ.get('FIG_FONT_BOLD'); _idx=int(os.environ.get('FIG_FONT_INDEX','0'))
if not _reg:
    fontdir=Path(os.environ['WINDIR'])/'Fonts'; _reg=str(fontdir/'malgun.ttf'); _bold=str(fontdir/'malgunbd.ttf')
def font(n,b=False):return ImageFont.truetype((_bold or _reg) if b else _reg,int(n),index=_idx)
def label(d,x,y,s,n=56,*,anchor='mm',fill=25,b=False):
    d.text((int(x),int(y)),s,fill=fill,font=font(n,b),anchor=anchor)
def box(d,x1,y1,x2,y2,*,fill=None,outline=80,w=4):
    d.rectangle((int(x1),int(y1),int(x2),int(y2)),fill=fill,outline=outline,width=w)
def line(d,xy,fill=35,w=4): d.line(tuple(int(v) for v in xy),fill=fill,width=w)
def img(w,h):return Image.new('L',(w,h),255)
def save(im,name):im.save(a.dest/name,dpi=(600,600),optimize=True)
def rotate(im,x,y,s,angle,n=54):
    glyph=Image.new('L',(max(230,len(s)*(n+2)),int(n*1.8)),255)
    label(ImageDraw.Draw(glyph),glyph.width/2,glyph.height/2,s,n)
    glyph=glyph.rotate(angle,Image.Resampling.BICUBIC,expand=True,fillcolor=255)
    at=(int(x-glyph.width/2),int(y-glyph.height/2))
    im.paste(glyph,at,Image.eval(glyph,lambda p:255-p))
def mark(d,x,y,g,r=16):
    x,y=int(x),int(y); c=[97,115,112,97][g]
    if g==0:d.ellipse((x-r,y-r,x+r,y+r),fill=c)
    elif g==1:d.rectangle((x-r,y-r,x+r,y+r),fill=c)
    elif g==2:d.polygon([(x,y-r),(x+r,y+r),(x-r,y+r)],fill=c)
    else:d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],fill=c)
group_lines=[('A 네트워크·','햅틱'),('B 로봇수술','작업부하'),('C VR/AR','실재감·플로'),('D 수술','디지털 트윈')]
def axes_q(im, *,y0,y1,x0,x1):
    d=ImageDraw.Draw(im)
    yy=lambda val:int(y1-(y1-y0)*val/12.45)
    line(d,(x0,y0,x0,y1),w=5);line(d,(x0,y1,x1,y1),w=5)
    for x in range(0,13,2):
        y=yy(x);line(d,(x0-18,y,x0,y),w=4);label(d,x0-25,y,str(x),56,anchor='rm')
    rotate(im,47,(y0+y1)/2,'6영역 품질평가 총점 (0–12)',90,62)
    return d,yy

LINE_STEP=80 if os.environ.get('FIG_FONT') else 88  # Noto CJK has taller line metrics than Malgun Gothic
def flow():
    required=['identified','db_identified','adjacent_identified','duplicates','duplicate_within','duplicate_between','screened','title_excluded','sought','not_retrieved','assessed','full_excluded','included']
    assert all(isinstance(ps[k],int) and ps[k]>=0 for k in required)
    assert ps['identified']==ps['db_identified']+ps['adjacent_identified']==ps['duplicates']+ps['screened']
    assert ps['duplicates']==ps['duplicate_within']+ps['duplicate_between']
    assert ps['screened']==ps['title_excluded']+ps['sought']
    assert ps['sought']==ps['not_retrieved']+ps['assessed']
    assert ps['assessed']==ps['full_excluded']+ps['included'] and ps['included']==N
    im=img(1812,1632);d=ImageDraw.Draw(im)
    f=lambda k:f"{ps[k]:,}"
    split=ps.get('title_split')
    if split:
        assert sum(split.values())==ps['title_excluded']
        titles=f"제외 {f('title_excluded')}건 (PubMed {split['PubMed']} · IEEE {split['IEEE']} · ACM {split['ACM']})"
    else:titles=f"제목·초록 단계 제외 {f('title_excluded')}건"
    exc_reason=ps.get('full_exclusion_label','')
    exc=f"원문 검토 {f('assessed')}건 → 제외 {f('full_excluded')}건"+(f" ({exc_reason})" if exc_reason else '')
    blocks=[
      (12,274,(f"전체 식별 {f('identified')}건 (DB {f('db_identified')} + 인접 HCI {f('adjacent_identified')})",
        f"PubMed {ps.get('db_pubmed',903):,} · IEEE Xplore {ps.get('db_ieee',593):,} · ACM DL {ps.get('db_acm',35):,}",
        f"검색 외 사전 지정 인접 HCI {f('adjacent_identified')}건"),False),
      (315,465,(f"중복 제거 {f('duplicates')}건 (DB 내 {f('duplicate_within')}, DB 간 {f('duplicate_between')})",),False),
      (509,738,(f"제목·초록 선별 {f('screened')}건",titles),False),
      (784,930,(f"원문 확보 시도 {f('sought')}건 → 미확보 {f('not_retrieved')}건",),False),
      (976,1134,(exc,),False),
      (1190,1608,(f"최종 분석 {N}편",f"PubMed {D['PubMed']} · IEEE {D['IEEE']} · ACM {D['ACM']} · 인접 HCI {D['Hand_AdjHCI']}",
         ' · '.join(f"{g} {k}" for g,k in zip('ABCD',G))),True)]
    for i,(y0,y1,L,last) in enumerate(blocks):
        d.rounded_rectangle((8,y0,1804,y1),radius=22,fill=(237 if last else 252),outline=45,width=6)
        for j,t in enumerate(L):
            n=65
            while d.textlength(t,font=font(n,last and j==0))>1740:n-=1
            label(d,906,(y0+y1)/2+(j-(len(L)-1)/2)*LINE_STEP,t,n,b=last and j==0)
        if i+1<len(blocks):
            end=blocks[i+1][0]-9;line(d,(906,y1,906,end-17),w=10)
            d.polygon([(884,end-22),(928,end-22),(906,end)],fill=40)
    save(im,'fig2_prisma.png')

def cluster():
    im=img(1738,1558);d,yy=axes_q(im,y0=66,y1=1270,x0=210,x1=1690)
    for g in range(4):
        x=388+370*g; L=[int(r['total_6domain']) for r in rows if r['evidence_group'].startswith('ABCD'[g]+'_')]
        q25,md,q75=np.quantile(L,[.25,.5,.75]);box(d,x-113,yy(q75),x+113,yy(q25),fill=243,outline=179,w=5)
        by=collections.Counter(L)
        drawn=collections.Counter()
        for t in sorted(L):
            n=by[t]; j=drawn[t];drawn[t]+=1;mark(d,x+((j+0.5)/n-0.5)*min(n*36,198),yy(t),g,16)
        line(d,(x-122,yy(md),x+122,yy(md)),fill=20,w=13)
        for j,t in enumerate((*group_lines[g],f'(n = {len(L)})')):label(d,x,1340+65*j,t,58)
    save(im,'fig3_cluster_scores.png')

def domain():
    im=img(1841,1649);d=ImageDraw.Draw(im);x0=467;x1=1615;top=209; bottom=1397
    scores=[[int(r[k]) for r in rows] for k in qkeys]
    names=['설계강도','표본정보','비교조건','객관지표','임상 외적타당도','보고완전성']
    cols=[227,158,64]
    sort=sorted(range(6),key=lambda k:(-np.mean(scores[k]),k))
    line(d,(x0,top,x0,bottom),w=5);line(d,(x0,bottom,x1,bottom),w=5)
    label(d,1700,164,'평균',58)
    for k,cc in enumerate(cols):
        x=640+250*k; box(d,x-95,76,x-43,121,fill=cc,outline=cc);label(d,x+32,99,f'{k}점',58)
    for j,i in enumerate(sort):
        x=x0;y=303+j*180
        label(d,x0-44,y,names[i],59,anchor='rm')
        for c,cc in enumerate(cols):
            count=scores[i].count(c); w=(x1-x0)*count/N
            if count:
                box(d,x,y-52,x+w,y+52,fill=cc,outline=250,w=2)
                if w>=37:label(d,x+w/2,y,str(count),52 if w>=70 else 45,fill=18 if c<2 else 255)
            x+=w
        label(d,1700,y,f'{np.mean(scores[i]):.2f}',58)
    for k in range(0,N+1,20):
        x=x0+k/N*(x1-x0);line(d,(x,bottom,x,bottom+17));label(d,x,bottom+49,str(k),54)
    label(d,(x0+x1)/2,1556,f'문헌 수 (N = {N})',65)
    save(im,'fig4_domain_profile.png')

def designs():
    im=img(1777,1781);d,yy=axes_q(im,y0=174,y1=1528,x0=208,x1=1730)
    keys=['ProspCtrlObs','RCT','ExpSim','ObsTechEval','PoCTechDev','ReviewPersp']
    names=[('전향','대조'),('무작위','대조'),('실험·','모의'),('관찰·','평가'),('개념','검증'),('고찰·','관점')]
    assert set(freq('study_design'))<=set(keys)
    for g in range(4):
        x=263+366*g;mark(d,x,75,g,17);label(d,x+43,75,f'근거군 {"ABCD"[g]}',54,anchor='lm')
    for j,k in enumerate(keys):
        xx=325+j*253;L=[r for r in rows if r['study_design']==k]
        by=collections.Counter(int(r['total_6domain']) for r in L);count=collections.Counter()
        for r in sorted(L,key=lambda r:(int(r['total_6domain']),r['paper_id'])):
            t=int(r['total_6domain']);z=count[t];count[t]+=1;n=by[t]
            mark(d,xx+((z+0.5)/n-0.5)*min(190,n*36),yy(t),'ABCD'.index(r['evidence_group'][0]),16)
        if L:
            m=np.median([int(r['total_6domain']) for r in L]);line(d,(xx-76,yy(m),xx+76,yy(m)),fill=20,w=14)
        for i,t in enumerate((*names[j],f'({len(L)})')):label(d,xx,1593+64*i,t,55)
    save(im,'fig5_design_scores.png')

def indicator():
    im=img(1585,2778);d=ImageDraw.Draw(im);X=np.array([[int(r[k]) for k in inds] for r in rows]);assert np.isin(X,[0,1]).all()
    mat=np.array([X[[r['evidence_group'].startswith(g+'_') for r in rows]].mean(axis=0)*100 for g in 'ABCD'])
    pairs=[]
    for i,j in combinations(range(6),2):
        k=int(np.sum(X[:,i]*X[:,j])); m1=int(X[:,i].sum());m2=int(X[:,j].sum())
        if min(m1,N-m1,m2,N-m2)==0:ph=0.
        else:ph=float((N*k-m1*m2)/math.sqrt(m1*m2*(N-m1)*(N-m2)))
        p=float(fisher_exact([[k,m1-k],[m2-k,N-m1-m2+k]]).pvalue)
        pairs.append((i,j,ph,p))
    pp=np.array([x[3] for x in pairs]);o=np.argsort(pp);s=pp[o]*len(pp)/np.arange(1,len(pp)+1);q=np.empty(len(pp));q[o]=np.minimum(1,np.minimum.accumulate(s[::-1])[::-1])
    sx=286;dx=151; yA=170; dy=185
    label(d,22,79,'a',76,b=True,anchor='lm');label(d,765,79,'근거군별 보고 비율 (%)',72,b=True)
    def shade_base(v):return round(252-v/100*215)
    for i in range(4):
        yy=yA+i*dy;label(d,sx-26,yy+dy/2,f'{"ABCD"[i]} (n={G[i]})',60,anchor='rm')
        for j in range(6):
            xx=sx+j*dx;v=float(mat[i,j]);col=shade_base(v);box(d,xx,yy,xx+dx,yy+dy,fill=col,outline=228,w=2)
            label(d,xx+dx/2,yy+dy/2,f'{v:.0f}',58,fill=250 if col<117 else 16)
    for j,t in enumerate(ilabel):rotate(im,sx+(j+.45)*dx,yA+4*dy+136,t,47,58)
    bx=1262
    for y in range(yA,yA+4*dy):line(d,(bx,y,bx+47,y),fill=shade_base(100*(yA+4*dy-y)/(4*dy)),w=1)
    for x in [0,20,40,60,80,100]:
        y=yA+4*dy*(1-x/100);line(d,(bx+47,y,bx+62,y),w=3);label(d,bx+79,y,str(x),51,anchor='lm')
    rotate(im,1518,yA+2*dy,'보고 비율 (%)',90)
    yB=1520;dyB=154
    label(d,22,1419,'b',76,b=True,anchor='lm');label(d,780,1419,'지표 범주 간 φ (* BH q < .05)',65,b=True)
    shade_signed=lambda z:round(247-min(abs(z),.6)/.6*(205 if z<0 else 145))
    for i,t in enumerate(ilabel):label(d,sx-26,yB+(i+.50)*dyB,t,60,anchor='rm')
    for j,t in enumerate(ilabel):rotate(im,sx+(j+.40)*dx,yB+6*dyB+116,t,47,58)
    for ix,(i,j,z,p) in enumerate(pairs):
        xx=sx+i*dx; yy=yB+j*dyB; col=shade_signed(z)
        box(d,xx,yy,xx+dx,yy+dyB,fill=col,outline=230,w=2)
        v=f'{z:.2f}'.replace('0.','.')
        label(d,xx+dx/2,yy+dyB/2,v+('*' if q[ix]<.05 else ''),56,fill=255 if col<117 else 20)
    for y in range(yB,yB+6*dyB):line(d,(bx,y,bx+47,y),fill=shade_signed(.6-1.2*(y-yB)/(6*dyB)),w=1)
    for z in [-.6,-.3,0,.3,.6]:
        y=yB+(6*dyB)*(.6-z)/1.2;line(d,(bx+47,y,bx+62,y),w=3);label(d,bx+79,y,f'{z:.1f}',49,anchor='lm')
    rotate(im,1518,yB+3*dyB,'φ 계수',90)
    save(im,'fig6_indicator_structure.png')

flow();cluster();domain();designs();indicator()
for f in sorted(a.dest.glob('fig[2-6]*.png')):
    with Image.open(f) as im: print(f.name,*im.size,im.mode,im.info.get('dpi'))

