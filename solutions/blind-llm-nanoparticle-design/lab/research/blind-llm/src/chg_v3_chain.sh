cd "$(dirname "$0")/.."
CHG_TAG=_v3t1L python3 src/chgcheck.py Dh 1,1,3,3,0,0,3,3,0,1,3,0,1,3,0,1,1,0,0,3,0,1,0,1,0,1,0,0,0,0 22-15,11-12,22-23 > results/chgnet_Dh_v3t1L.log 2>&1
CHG_TAG=_v3t1F python3 src/chgcheck.py Dh 1,1,3,3,0,0,3,3,0,1,4,0,1,3,0,1,1,0,0,3,0,1,0,1,0,1,0,0,0,0 11-12,22-15,17-12 > results/chgnet_Dh_v3t1F.log 2>&1
CHG_TAG=_v3t2L python3 src/chgcheck.py Dh 0,1,4,4,0,0,4,4,0,0,4,0,0,4,0,1,1,0,1,4,0,4,0,1,0,1,0,0,0,0 17-18,29-23,14-15 > results/chgnet_Dh_v3t2L.log 2>&1
CHG_TAG=_v3t2F python3 src/chgcheck.py Dh 1,1,4,4,0,0,4,4,0,1,4,0,0,4,0,1,1,0,1,4,0,1,0,1,0,1,0,0,0,0 17-18,17-9,8-9 > results/chgnet_Dh_v3t2F.log 2>&1
CHG_TAG=_v3t2R python3 src/chgcheck.py Dh 3,1,4,4,0,0,4,4,0,0,4,0,0,4,0,1,1,0,1,4,0,3,0,1,0,1,0,0,0,0 29-23,17-18,14-15 > results/chgnet_Dh_v3t2R.log 2>&1
CHG_TAG=_v3t3L python3 src/chgcheck.py Dh 1,1,4,4,0,1,4,4,0,1,4,1,0,4,0,0,0,0,1,4,0,0,0,1,0,1,0,0,0,0 22-18,17-18,8-5 > results/chgnet_Dh_v3t3L.log 2>&1
CHG_TAG=_v3t3R python3 src/chgcheck.py Dh 4,1,4,1,0,0,4,1,0,1,4,0,1,4,0,1,1,0,0,4,0,4,0,1,0,1,0,0,0,0 11-12,22-15,17-12 > results/chgnet_Dh_v3t3R.log 2>&1
CHG_TAG=_v3t4F python3 src/chgcheck.py Dh 1,0,4,4,0,1,4,4,0,1,4,0,0,4,0,1,1,0,1,3,0,1,0,1,0,1,0,0,0,0 17-18,17-9,8-9 > results/chgnet_Dh_v3t4F.log 2>&1
CHG_TAG=_v3t5R python3 src/chgcheck.py Dh 4,1,4,4,0,0,4,4,0,0,4,0,0,4,0,1,1,0,1,4,0,4,0,1,0,1,0,0,0,0 17-18,29-23,14-15 > results/chgnet_Dh_v3t5R.log 2>&1
