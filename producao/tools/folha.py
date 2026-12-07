import sys,glob,os
from PIL import Image, ImageDraw, ImageFont
d=sys.argv[1]; out=sys.argv[2]; names=sys.argv[3].split(',')
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',20)
ims=[]
for n in names:
    p=os.path.join(d,n+'.png')
    if not os.path.exists(p): continue
    im=Image.open(p); w=330; im=im.resize((w,int(im.height*w/im.width))); ims.append((n,im))
H=max(i.height for _,i in ims)+30; W=len(ims)*(330+12)
c=Image.new('RGB',(W,H),(50,50,50)); dr=ImageDraw.Draw(c); x=0
for n,i in ims: dr.text((x+4,4),n,fill='white',font=f); c.paste(i,(x,30)); x+=342
c.save(out)
