from cenas import *
ims=[Image.fromarray(np.clip(frame(tg,i),0,255).astype(np.uint8)).resize((360,640)) for tg,i in [(0.5,0),(9.9,2),(25.6,5),(31,6)]]
ims.append(Image.fromarray(np.clip(frame_preco(52),0,255).astype(np.uint8)).resize((360,640)))
sh=Image.new('RGB',(360*5,640),'white')
for k,im in enumerate(ims): sh.paste(im,(k*360,0))
sh.save('/home/claude/trk/prova2.png')
