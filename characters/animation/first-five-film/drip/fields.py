F=[('sc',1),('ro',3),('ta',3),('fov',1),('time',1),('root',3),('yaw',1),('show',1),('hip',3),('up',3),('tw',1),('hr',3),
('er',3),('wr',3),('el',3),('wl',3),('gr',1),('gl',1),('kr',3),('ar',3),('pr',1),('kl',3),('al',3),('pl',1),
('face',1),('ft',3),('eye',1),('mouth',1),('fish',1),('fishp',3),('tglow',1),('tint',1),('crack',1),
('ih',16),('pov',1),('pa',3),('pb',3),('pg',1),
('lp',9),('lc',9),('lflag',3),('md',3),('mc',3),('mv',3),('moonvis',1),('au',3),('ad',3),('fogc',3),('fogd',1),('glow',1),('ray',1),
('nth',1),('th',90),('thr',1),('sign',1),('hole',1),('knk',1),('beast',1),('nf',1),('fp',40),('wet',1),('exp',1),('bedon',1),('hum',1)]
def header(): open('u.h','w').write('typedef struct{'+''.join(('V %s;'%n if k==3 and n not in('lflag',) else 'float %s%s;'%(n,'' if k==1 else '[%d]'%k)) for n,k in F)+'}U_;\n')
if __name__=='__main__': header()
