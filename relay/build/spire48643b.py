def show(p):
 import laneprelude as lp
 assert '"' not in p and '\n' not in p
 return 'print "'+p+'"\n'
def jisp(s):
 import laneprelude as lp
 from goteamd import clean
 assert s.startswith('print "') and s.endswith('"\n')
 body=lp.jisp(lp.grouped(wraptarget(s))).strip()[len('(std.out.puts '):-1]
 return "(std.out.puts (Array.prototype.join.call (Array "+clean('print "')+' '+body+' '+clean('"\n')+") ''))\n"
def wraptarget(s):
 from laneprelude import D,codes
 dec={c[:-1]:chr(i) for i,c in enumerate(codes)}
 return D.join(''.join(dec[x] for x in part.split('!')[:-1]) for part in s[7:-2].split(D))
wrap={'ss43':show,'jisp':jisp}
labels={'ss43':['ScratchScript','ScratchScript terminal and counted loops / CPython WASI']}
def register(reg):
 reg('ss43','python',['-B','/tools/spire48643b.py'],[('loop 3 {\nprint "hi"\n}\n','hihihi'),('print "A"\nclear\nprint "B"\nnewln\n','B\n'),('loop 2 {\nloop 3 {\nprint "."\n}\nnewln\n}\n','...\n...\n')],'rosettacode.org/wiki/Category:ScratchScript?oldid=299767')
