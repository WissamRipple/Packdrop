# Packtowns logga som vektor, samma mått som TikTok-bilden (1080 x 1080).
import json,os
SPARAD=os.path.join(os.path.dirname(os.path.realpath(__file__)),'logga.json')  # den färdiga loggan, så att hemsidan går att bygga utan fontTools
try:
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    from fontTools.pens.boundsPen import BoundsPen
except ImportError: TTFont=None
if TTFont:F=TTFont(os.path.join(os.path.dirname(os.path.realpath(__file__)),'..','docs','anton.woff'));G=F.getGlyphSet();C=F.getBestCmap();U=F['head'].unitsPerEm
ADV={"PACK":[0,457.52,942.87,1416.99],"TOWN":[0,395.51,881.84,1593.75],"PACKTOWN":[0,457.52,942.87,1416.99,1889.16,2284.67,2771.0,3482.91]}
def n(v): return f'{v:.2f}'.rstrip('0').rstrip('.')
def ord_(s,x,y,b,h,k=1,ox=0,oy=0):
    """Ordet s med bokstävernas verkliga kanter i rutan x,y,b,h. Ger banan och rutan för hålet i O."""
    L=[(C[ord(c)],a*U/1000) for c,a in zip(s,ADV[s])];xs=[];ys=[]
    for g,a in L:
        p=BoundsPen(G);G[g].draw(p);xs+=[p.bounds[0]+a,p.bounds[2]+a];ys+=[p.bounds[1],p.bounds[3]]
    sx=b/(max(xs)-min(xs));sy=h/(max(ys)-min(ys));d='';hal=None
    for (g,a),c in zip(L,s):
        sp=SVGPathPen(G,ntos=n);G[g].draw(TransformPen(sp,(sx*k,0,0,-sy*k,((a-min(xs))*sx+x)*k+ox,(max(ys)*sy+y)*k+oy)));d+=sp.getCommands()
        if c=='O':
            p=BoundsPen(G);G[g].draw(p);m=((p.bounds[0]+p.bounds[2])/2+a-min(xs))*sx+x;hal=(m,)
    return d,hal[0]*k+ox if hal else None
def form(w,h,cx,cy,t=15,k=1,ox=0,oy=0):
    P=lambda x,y:f'{n((x+cx)*k+ox)} {n((y+cy)*k+oy)}';s=w/t;a=s*.45;d='M'+P(-w/2,-h/2+a)
    for i in range(t): d+='L'+P(-w/2+s*(i+.5),-h/2)+'L'+P(-w/2+s*(i+1),-h/2+a)
    d+='Q'+P(w/2+w*.018,0)+' '+P(w/2,h/2-a)
    for i in range(t,0,-1): d+='L'+P(-w/2+s*(i-.5),h/2)+'L'+P(-w/2+s*(i-1),h/2-a)
    return d+'Q'+P(-w/2-w*.018,0)+' '+P(-w/2,-h/2+a)+'z'
def rekt(x,y,w,h): return f'M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z'
def pase(k=1,ox=0,oy=0):
    a,_=ord_('PACK',254,250,572,282,k,ox,oy);b,hx=ord_('TOWN',254,548,572,282,k,ox,oy)
    return dict(form=form(660,822,540,540,15,k,ox,oy),ord=a+b,hal=rekt(hx-26*k,578*k+oy,52*k,222*k),veck=[rekt((210)*k+ox,(129+60)*k+oy,660*k,4*k),rekt(210*k+ox,(951-64)*k+oy,660*k,4*k)])
def ordbild(b=800,h=200):
    if not TTFont: return tuple(json.load(open(SPARAD,encoding='utf-8'))[f'{b}x{h}'])
    d,hx=ord_('PACKTOWN',0,0,b,h);return d,rekt(hx-b*.014,h*.1,b*.028,h*.8)
if __name__=='__main__':
    p=pase();print({k:len(str(v)) for k,v in p.items()})
