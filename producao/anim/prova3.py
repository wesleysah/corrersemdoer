from cenas2 import *
ts=[(2.0,0),(8.0,1),(11.5,2),(14.8,3),(20,4),(25.5,5),(27.5,5),(30.5,6),(34.5,7),(35.8,7),(37.5,8),(37.98,8),(38.3,8),(40.0,8),(40.9,9),(45,9)]
ims=[Image.fromarray(np.clip(frame(tg,i),0,255).astype(np.uint8)).resize((216,384)) for tg,i in ts]
for tg in (48.0,50.6,53.5): ims.append(Image.fromarray(np.clip(frame_preco(tg),0,255).astype(np.uint8)).resize((216,384)))
sh=Image.new('RGB',(216*10,384*2),'white')
for k,im in enumerate(ims): sh.paste(im,((k%10)*216,(k//10)*384))
sh.save('/home/claude/trk/prova3.png')
Image.fromarray(np.clip(frame_preco(54.0),0,255).astype(np.uint8)).save('/home/claude/trk/preco2.png')
