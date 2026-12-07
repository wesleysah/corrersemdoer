import numpy as np, cv2
from PIL import Image
UP='/mnt/user-data/uploads/'
FOTOS={5:'469d2215',7:'20a6bb2b',10:'ad6e9281'}
_cache={}
def _inter(l1,l2):
    (vx1,vy1,x1,y1),(vx2,vy2,x2,y2)=l1,l2
    A=np.array([[vx1,-vx2],[vy1,-vy2]]);b=np.array([x2-x1,y2-y1])
    t=np.linalg.solve(A,b)[0];return np.array([x1+vx1*t,y1+vy1*t])
def geometria(foto):
    if foto in _cache: return _cache[foto]
    a=np.array(Image.open(UP+FOTOS[foto]+'-image.png').convert('RGBA')).astype(np.int16)
    R,G,B,A=a[...,0],a[...,1],a[...,2],a[...,3]
    sc=G-np.maximum(R,B)
    g=((sc>45)&(A>200)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(g);k=1+np.argmax(st[1:,4]);g=(lab==k).astype(np.uint8)
    pts=cv2.findNonZero(g);hull=cv2.convexHull(pts)
    tela=np.zeros(g.shape,np.uint8);cv2.fillPoly(tela,[hull],1)
    ys_,xs_=np.nonzero(tela);Y0,Y1,X0,X1=ys_.min(),ys_.max(),xs_.min(),xs_.max()
    def lado(kind):
        P=[]
        if kind in('L','R'):
            for y in range(int(Y0+(Y1-Y0)*.2),int(Y1-(Y1-Y0)*.2)):
                r=np.nonzero(tela[y])[0]
                if len(r): P.append((r[0] if kind=='L' else r[-1]+1,y))
        else:
            for x in range(int(X0+(X1-X0)*.25),int(X1-(X1-X0)*.25)):
                col=np.nonzero(tela[:,x])[0]
                if len(col): P.append((x,col[0] if kind=='T' else col[-1]+1))
        return cv2.fitLine(np.float32(P),cv2.DIST_HUBER,0,0.01,0.01).ravel()
    T,Rr,Bt,L=lado('T'),lado('R'),lado('B'),lado('L')
    q=np.float32([_inter(L,T),_inter(T,Rr),_inter(Rr,Bt),_inter(Bt,L)])
    # ilha: componentes escuros dentro da tela, no topo, estreitos
    dark=((np.maximum(np.maximum(R,G),B)<90)&(tela>0)).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(dark)
    ys=np.nonzero(tela)[0];y0,y1=ys.min(),ys.max();xs=np.nonzero(tela)[1];W=xs.max()-xs.min()
    ilha=np.zeros_like(dark)
    for j in range(1,n):
        x,y,w,h,ar=st[j]
        if y<y0+(y1-y0)*0.08 and w<W*0.45 and w>W*0.15 and ar>50: ilha|=(lab==j)
    ilha=cv2.dilate(ilha,np.ones((3,3),np.uint8))
    # máscara final: tela menos ilha, recuada 1 px e suavizada
    m=(tela&(1-ilha)).astype(np.uint8)*255
    m=cv2.erode(m,np.ones((3,3),np.uint8),1)
    m=cv2.GaussianBlur(m,(0,0),0.9)
    _cache[foto]=(a.astype(np.uint8),q,m,tela)
    return _cache[foto]
from PIL import ImageDraw, ImageFont
OSF='/usr/share/fonts/truetype/google-fonts/ofl/opensans/OpenSans[wdth,wght].ttf'
def barra(im):
    W=im.width;k=W/393;d=ImageDraw.Draw(im)
    f=ImageFont.truetype(OSF,int(16.5*k))
    try:f.set_variation_by_axes([650,100])
    except Exception:pass
    cor=(20,24,40);cy=int(28*k)
    t='9:41';w=d.textlength(t,font=f);d.text((int(64*k-w/2),cy),t,font=f,fill=cor,anchor='lm')
    # sinal
    x=int(300*k)
    for i,h in enumerate([4,6,8,10.5]):
        d.rounded_rectangle((x+i*5*k,cy+ (5.5-h)*k*0.9+k*0.0, x+i*5*k+3*k, cy+5.5*k*0.9),int(k),fill=cor)
    # wifi
    wx=int(333*k)
    for r in (11,7.5,4):
        d.pieslice((wx-r*k,cy-r*k+3*k,wx+r*k,cy+r*k+3*k),225,315,fill=cor)
        if r>4: d.pieslice((wx-(r-2)*k,cy-(r-2)*k+3*k,wx+(r-2)*k,cy+(r-2)*k+3*k),225,315,fill=im.getpixel((int(wx),int(cy+40*k))))
    # bateria
    bx=int(350*k)
    d.rounded_rectangle((bx,cy-6*k,bx+25*k,cy+6*k),int(3.5*k),outline=(110,112,125),width=max(1,int(1.1*k)))
    d.rounded_rectangle((bx+2*k,cy-4*k,bx+23*k-2*k,cy+4*k),int(2*k),fill=cor)
    d.rounded_rectangle((bx+26*k,cy-2*k,bx+27.5*k,cy+2*k),int(k),fill=(110,112,125))
    return im
def tela(foto,shot,brilho=True):
    a,q,m,tmask=geometria(foto)
    sc=np.array(barra(Image.open(shot).convert('RGB')));H,W=sc.shape[:2]
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),q)
    warp=cv2.warpPerspective(sc,M,(a.shape[1],a.shape[0]),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    # leve ajuste de tom de tela fotografada
    warp=warp*0.97+3
    if brilho:
        h,w=tmask.shape;yy,xx=np.mgrid[0:h,0:w]
        ys,xs=np.nonzero(tmask);cx,cy=xs.mean(),ys.mean()
        # reflexo diagonal muito sutil
        v=((xx-cx)*0.55+(yy-cy)*-0.83)/max(h,w)
        gl=np.clip((v+0.05)*3.2,0,1)*0.06
        warp=warp+(255-warp)*gl[...,None]
        # sombra interna fina na borda da tela
        inner=cv2.GaussianBlur(cv2.erode(tmask*255,np.ones((5,5),np.uint8),2),(0,0),3)/255.0
        warp=warp*(0.86+0.14*inner[...,None])
    out=a.astype(np.float32);al=(m/255.0)[...,None]
    # remove vazamento verde na moldura
    band=(cv2.dilate(tmask,np.ones((9,9),np.uint8))>0)
    gg=out[...,1];mx=np.maximum(out[...,0],out[...,2]);fix=band&(gg>mx)
    out[...,1]=np.where(fix,mx+ (gg-mx)*0.0,gg)
    out[...,:3]=out[...,:3]*(1-al)+warp*al
    out[...,3]=np.maximum(out[...,3],m)
    return Image.fromarray(np.clip(out,0,255).astype(np.uint8)),M
