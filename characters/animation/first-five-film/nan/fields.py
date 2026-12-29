F=[('sc',1),('ro',3),('ta',3),('fov',1),('time',1),('root',3),('yaw',1),('rk',1),('hip',3),('chest',3),('neck',3),('head',3),('hr',3),('sr',3),('er',3),('wr',3),('sl',3),('el',3),('wl',3),('gr',1),('gl',1),('hemx',1),('hemz',1),('seat',1),('kn',3),('ft',3),('mouth',1),('eye',1),('show',1),('chair',1),('needle',1),
('lp',9),('lc',9),('lflag',3),('md',3),('mc',3),('mv',3),('moonvis',1),('au',3),('ad',3),('fogc',3),('fogd',1),('glow',1),('ray',1),
('nth',1),('th',180),('thr',1),('npe',1),('pe',36),('ice',1),('door',1),('st',9),('turn',9),('look',2),('sew',1),('pov',1),('pa',3),('pb',3),('pg',1),('exp',1),('frost',1)]
def header(): open('u.h','w').write('typedef struct{'+''.join(('V %s;'%n if k==3 and n not in('lflag',) else 'float %s%s;'%(n,'' if k==1 else '[%d]'%k)) for n,k in F)+'}U_;\n')
if __name__=='__main__': header()
