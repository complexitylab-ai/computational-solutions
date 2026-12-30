cd "$(dirname "$0")/.."
CHG_TAG=_Asur8 python3 src/chgcheck.py Dh 1,2,4,4,0,0,1,1,0,1,1,0,0,3,0,1,0,0,0,2,0,0,0,1,0,0,0,0,0,4 21-23,22-23,21-15 > results/chgnet_Dh_Asur8.log 2>&1
CHG_TAG=_Asur1 python3 src/chgcheck.py Dh 2,2,4,4,0,0,3,2,0,1,2,0,1,1,0,1,1,0,0,1,0,4,0,0,0,0,0,0,0,0 11-12,22-15,17-12 > results/chgnet_Dh_Asur1.log 2>&1
CHG_TAG=_Asur9 python3 src/chgcheck.py Dh 3,2,3,3,0,0,1,1,0,2,3,0,0,1,0,0,1,0,1,2,0,2,0,0,0,0,0,0,0,0 8-9,17-9,14-9 > results/chgnet_Dh_Asur9.log 2>&1
