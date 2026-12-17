#!/bin/bash
# usage: par.sh module "CFG1" "CFG2" ...  (each CFG like "A=1 B=2"); runs in parallel, prints first lines
mod=$1; shift
i=0
for cfg in "$@"; do
  i=$((i+1))
  ( env $cfg python3 go.py $mod > par_$i.txt 2>&1; echo "[$cfg] $(head -1 par_$i.txt)" ) &
done
wait
