#!/bin/bash
# dis.sh START END (virtual addresses hex, base 0x100000)
s=$(( $1 - 0x100000 )); e=$(( $2 - 0x100000 ))
llvm-objdump-18 -D --triple=armv6k-none-eabi --start-address=$s --stop-address=$e ${3:-/home/claude/crash/o.elf} | python3 -c "
import sys,re
for l in sys.stdin:
    m=re.match(r'\s*([0-9a-f]+):(.*)',l)
    if m: print('%x:%s'%(int(m.group(1),16)+0x100000,m.group(2)))
"
