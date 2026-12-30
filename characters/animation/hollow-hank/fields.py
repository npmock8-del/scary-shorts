F=[('sc',1),('ro',3),('ta',3),('fov',1),('time',1),('root',3),('yaw',1),('show',1),('hip',3),('up',3),('tw',1),('hr',3),
('er',3),('wr',3),('el',3),('wl',3),('gr',1),('gl',1),('kr',3),('ar',3),('pr',1),('kl',3),('al',3),('pl',1),
('sk',3),('wear',1),('mouth',1),('eyes',1),('hat',1),
('lp',9),('lc',9),('lflag',3),('md',3),('mc',3),('mv',3),('sunvis',1),('au',3),('ad',3),('fogc',3),('fogd',1),('glow',1),('exp',1),
('ncp',1),('cp',98),('posts',1),('p2',3),('sign',1),('snow',1),
('jk',1),('jp',3),('jyaw',1),('jfill',1),('jh',1),('jhp',1),('jer',3),('jwr',3),('jel',3),('jwl',3),('jg',1),
('crw',1),('crp',3),('cryaw',1),('crf',1),('crh',1),('birds',1)]
def header(): open('u.h','w').write('typedef struct{'+''.join(('V %s;'%n if k==3 and n!='lflag' else 'float %s%s;'%(n,'' if k==1 else '[%d]'%k)) for n,k in F)+'}U_;\n')
if __name__=='__main__': header()
