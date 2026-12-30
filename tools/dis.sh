#!/bin/sh
# tools/dis.sh START END : slice of the disassembly without the opcode column
cd "$(dirname "$0")/.."; awk -v a="x$1" -v b="x$2" '{k="x" $1} k>=a && k<=b{$2="";print}' work/source/dis.txt; echo ----
