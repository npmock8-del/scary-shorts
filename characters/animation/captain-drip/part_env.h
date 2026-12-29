static float lakeH(V p){float n=fbm(v(p.x*.55f+3,0,p.z*.55f),3);float dr=ss(.52f,.75f,n)*.07f;dr+=(U.sign>.5f?1.f:0.f)*ss(.7f,1.6f,p.z)*.22f*(.6f+.8f*n);return dr;}
