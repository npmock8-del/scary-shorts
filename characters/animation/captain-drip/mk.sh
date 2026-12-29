B="-Ofast -march=native -mprefer-vector-width=256 -shared -fPIC"
rm -f *.gcda; gcc $B -fprofile-generate -o drip.so drip.c -lm && python3 shoot.py still 3.0 13.5 30 > /dev/null && gcc $B -fprofile-use -Wno-missing-profile -o drip.so drip.c -lm
