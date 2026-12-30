import sys,shoot,cv2
shoot.RW,shoot.RH=324,576
for a in sys.argv[2:]: t=float(a); cv2.imwrite(f'q_{a}.jpg',shoot.post(t,*shoot.raw(t))[...,::-1])
