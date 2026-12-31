def recall(s):
 assert s.isascii()
 depth=0
 for c in s:
  if c=='(':depth+=1
  elif c==')':
   depth-=1
   if depth<0:break
 if depth==0:return "("+s+")"
 return '('+s.translate({40:') { (',41:') } ('})+')'
wrap={'recall':recall}
labels={'recall':['Recall','Scheme recursive stack evaluator']}
def register(reg):
 reg('recall','qjs',['--std','--script','/tools/schemethirtythree/recall.js'],[
 ("#7#4[,'1$]_.","11"),
 ('#3[:.,$]','3210'),
 ('#1#2#3+1=...','321'),
 ('#1#2#3<>...','312'),
 ('(comment)-(abc(x))/{(Z)}','abc(x)\n(Z)'),
 (recall('hi)there(\n'),'hi)there(\n')],
 'esolangs.org/w/index.php?title=Recall&oldid=184316')
