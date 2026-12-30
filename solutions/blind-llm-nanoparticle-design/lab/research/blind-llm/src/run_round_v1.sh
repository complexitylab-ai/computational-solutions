#!/bin/bash
# usage (from the research folder): src/run_round_v1.sh <shape> <b2|f1|...> <round>
cd "$(dirname "$0")/.."; S=$1; T=$2; N=$3; F=transcripts/rounds2/${S}_${T}_r${N}.json
if [[ $T == f* ]]; then python3 src/fusion.py step $S $T $F 2>&1 | grep -v -i warn > transcripts/rounds2/${S}_${T}_r${N}_results.txt
else PILOT_TAG=_$T python3 src/pilot.py eval $S $F 2>&1 | grep -v -i warn > transcripts/rounds2/${S}_${T}_r${N}_results.txt; fi
cat transcripts/rounds2/${S}_${T}_r${N}_results.txt
