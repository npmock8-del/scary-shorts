import sys,glob,cv2,numpy as np
o=sys.argv[1]; n=int(sys.argv[2]); f=sys.argv[3:]; f=sorted(f,key=lambda s:float(s.rsplit('_',1)[-1][:-4])); I=[]
for x in f:
    i=cv2.resize(cv2.imread(x),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(i,x.rsplit('_',1)[-1][:-4],(6,20),0,.6,(255,255,255),1); I.append(i)
while len(I)%n: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+n]) for i in range(0,len(I),n)]))
