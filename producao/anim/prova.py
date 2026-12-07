from cenas import *
import time
ts=[(0.5,0),(3.0,0),(7.0,1),(8.5,1),(9.9,2),(13.2,2),(14.5,3),(19,4),(25.6,5),(31,6),(33.7,7),(35,7),(38,8),(43,9)]
ims=[]
t=time.time()
for tg,i in ts:
    ims.append(Image.fromarray(np.clip(frame(tg,i),0,255).astype(np.uint8)).resize((270,480)))
for tg in (49.3,51.5): ims.append(Image.fromarray(np.clip(frame_preco(tg),0,255).astype(np.uint8)).resize((270,480)))
print('s/frame', (time.time()-t)/len(ims))
sh=Image.new('RGB',(270*6,480*3),'white')
for k,im in enumerate(ims): sh.paste(im,((k%6)*270,(k//6)*480))
sh.save('/home/claude/trk/prova.png')
Image.fromarray(np.clip(frame_preco(52),0,255).astype(np.uint8)).save('/home/claude/trk/preco.png')
