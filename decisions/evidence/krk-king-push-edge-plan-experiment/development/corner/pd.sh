#!/bin/bash
# usage: pd.sh module tag "CFG" ... ; runs diag in parallel, output to d_<module>_<n>.txt
mod=$1; shift
i=0
for cfg in "$@"; do
  i=$((i+1))
  ( env $cfg python3 diag.py $mod 3 > d_${mod}_$i.txt 2>&1; echo "[$cfg] $(head -1 d_${mod}_$i.txt)" ) &
done
wait
