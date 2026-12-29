python3 shoot.py still direct "$@" && python3 - "$@" <<'P'
import cv2,numpy as np,sys
I=[]
for a in sys.argv[1:]:
    i=cv2.resize(cv2.imread('st/'+a.replace(':','_')+'.jpg'),(640,360),interpolation=3); cv2.putText(i,a,(8,24),0,.7,(255,255,255),2); I.append(i)
while len(I)%3: I.append(I[0]*0)
cv2.imwrite('s.jpg',np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
P
