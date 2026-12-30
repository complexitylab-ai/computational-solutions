cd "$(dirname "$0")/.."
while pgrep -f chg_v3_chain.sh >/dev/null; do sleep 30; done
CHG_TAG=_v3t6F python3 src/chgcheck.py Dh 2,1,4,4,0,0,4,4,0,0,4,0,1,4,0,1,1,0,1,4,0,1,0,1,0,1,0,0,0,0 17-18,11-12,17-12 > results/chgnet_Dh_v3t6F.log 2>&1
CHG_TAG=_v3t6R python3 src/chgcheck.py Dh 1,1,4,4,0,1,3,3,1,1,4,0,0,4,0,0,0,0,1,4,0,0,0,2,0,2,0,0,0,0 28-25,11-5,17-9 > results/chgnet_Dh_v3t6R.log 2>&1
CHG_TAG=_v3t7L python3 src/chgcheck.py Dh 2,1,4,4,0,0,4,4,0,1,4,0,1,4,0,1,1,0,0,4,0,2,0,1,0,1,0,0,0,0 11-12,17-12,22-15 > results/chgnet_Dh_v3t7L.log 2>&1
CHG_TAG=_v3t7F python3 src/chgcheck.py Dh 1,0,3,3,0,1,4,4,0,1,4,0,0,4,0,1,1,0,1,4,0,1,0,1,0,1,0,0,0,0 17-18,17-9,11-5 > results/chgnet_Dh_v3t7F.log 2>&1
CHG_TAG=_v3t7R python3 src/chgcheck.py Dh 3,0,4,4,0,1,4,4,0,0,4,3,0,4,0,1,0,0,1,4,0,0,0,1,0,1,0,0,0,0 21-15,17-18,8-5 > results/chgnet_Dh_v3t7R.log 2>&1
CHG_TAG=_v3t8F python3 src/chgcheck.py Dh 1,1,3,4,0,0,4,4,0,1,4,0,0,4,0,1,1,0,1,4,0,1,0,1,0,1,0,0,0,0 17-18,17-9,8-9 > results/chgnet_Dh_v3t8F.log 2>&1
CHG_TAG=_v3t9L python3 src/chgcheck.py Dh 1,1,3,3,0,0,3,4,0,1,3,0,1,3,0,1,3,0,0,3,0,1,0,1,0,1,0,0,0,0 11-12,22-15,17-12 > results/chgnet_Dh_v3t9L.log 2>&1
CHG_TAG=_v3t9F python3 src/chgcheck.py Dh 1,1,3,4,0,0,4,4,0,1,4,0,0,4,0,1,1,0,1,4,0,0,0,1,0,1,0,3,0,0 21-16,22-18,17-18 > results/chgnet_Dh_v3t9F.log 2>&1
CHG_TAG=_v3t9R python3 src/chgcheck.py Dh 1,1,3,4,0,1,3,4,0,1,3,1,0,3,0,1,0,0,0,3,0,0,0,1,0,1,0,0,0,0 8-5,21-15,4-5 > results/chgnet_Dh_v3t9R.log 2>&1
