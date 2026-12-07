import cv2,numpy as np,sys,json
path,out=sys.argv[1],sys.argv[2]
cap=cv2.VideoCapture(path);fps=cap.get(5)
prev=None;rows=[];t=0
while True:
    ok,f=cap.read()
    if not ok:break
    g=cv2.cvtColor(cv2.resize(f,(360,int(360*f.shape[0]/f.shape[1]))),cv2.COLOR_BGR2GRAY)
    if prev is not None:
        p0=cv2.goodFeaturesToTrack(prev,400,0.01,6)
        tx=ty=rot=sc=0;mag=0;cut=0
        if p0 is not None:
            p1,st,_=cv2.calcOpticalFlowPyrLK(prev,g,p0,None)
            a,b=p0[st==1],p1[st==1]
            if len(a)>10:
                M,inl=cv2.estimateAffinePartial2D(a,b)
                if M is not None:
                    sc=float(np.hypot(M[0,0],M[1,0]));rot=float(np.degrees(np.arctan2(M[1,0],M[0,0])))
                    tx,ty=float(M[0,2]),float(M[1,2])
                mag=float(np.median(np.linalg.norm(b-a,axis=1)))
        d=float(np.mean(cv2.absdiff(prev,g)))
        rows.append(dict(t=round(t/fps,3),tx=round(tx,1),ty=round(ty,1),rot=round(rot,2),scale=round(sc,4),flow=round(mag,2),diff=round(d,1)))
    prev=g;t+=1
json.dump(dict(fps=fps,rows=rows),open(out,'w'))
