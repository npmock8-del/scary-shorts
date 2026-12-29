export RES=1920,1080,1280,720
cd trio; python3 shoot.py full direct L r1 r2 r3 p1 s1 town s2 s3 outro p2 p3 p4 p5
cd ../nan; python3 shoot.py full L rv; python3 shoot.py full L
cd ../drip; python3 shoot.py full L rv; python3 shoot.py full L; echo JOBDONE
