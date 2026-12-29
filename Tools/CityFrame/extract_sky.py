# Cuts the pure-arithmetic half of PerfectWorldSky.{h,cpp} (no Unreal world) into one include, unchanged, so it can run without the engine.
import sys
src,out=sys.argv[1:3]
h=open(src+'/PerfectWorldSky.h',encoding='utf-8').read(); c=open(src+'/PerfectWorldSky.cpp',encoding='utf-8').read()
cut=lambda t:t[t.index('namespace PWSky\n'):t.index('} // namespace PWSky')]+'} // namespace PWSky\n'
open(out,'w',encoding='utf-8').write(cut(h)+cut(c))
