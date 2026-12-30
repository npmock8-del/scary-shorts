B="-Ofast -march=native -mprefer-vector-width=256 -shared -fPIC"
rm -f *.gcda; gcc $B -fprofile-generate -o hank.so hank.c -lm && python3 few.py x 3.0 17 24.6 31 40 45 > /dev/null && gcc $B -fprofile-use -Wno-missing-profile -o hank.so hank.c -lm
