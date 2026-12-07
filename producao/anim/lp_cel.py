from anim import *
import glob
MOV='/home/claude/anim/mov/'
def fr(nome,k):
    fs=sorted(glob.glob(f'{MOV}{nome}_*.jpg')); im=cv2.cvtColor(cv2.imread(fs[min(k,len(fs)-1)]),cv2.COLOR_BGR2RGB)
    return np.array(barra(Image.fromarray(im)))
SEL=[('hoje','c10',200,5),('corre','c1',40,5),('onde','c6',100,5),('freio','c6',140,5),('jornada','c5',224,5),('evolucao','c8',95,5),('forca','c7',60,5)]
os.makedirs('/home/claude/corrersemdoer/img/app',exist_ok=True)
for nome,cena,k,foto in SEL:
    ph=celular(foto,fr(cena,k)); a=ph[...,3]
    ys,xs=np.nonzero(a>8); im=Image.fromarray(np.clip(ph,0,255).astype(np.uint8),'RGBA').crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    im=im.resize((int(im.width*1000/im.height),1000),Image.LANCZOS)
    im.save(f'/home/claude/corrersemdoer/img/app/{nome}.webp',quality=86,method=6)
    print(nome,im.size,os.path.getsize(f'/home/claude/corrersemdoer/img/app/{nome}.webp')//1024,'KB')
