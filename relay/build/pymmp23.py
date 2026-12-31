import json
def microlas(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def minicat(s):
 assert s.endswith('\n') and '"' not in s
 return '(escriure (citar "' + s[:-1] + '"))\n'
def ponk(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27')
 # Split before interpolation can start. Pairwise joins bound expression depth.
 parts=text.split('{')
 args=["'"+t+("{" if i+1<len(parts) else "")+"'" for i,t in enumerate(parts)]
 while len(args)>1:
  args=['('+args[i]+' + '+args[i+1]+')' if i+1<len(args) else args[i] for i in range(0,len(args),2)]
 return 'Show '+args[0]+'\n'
wrap={'microlas':microlas,'minicat':minicat,'ponk':ponk}
labels={'microlas':['micro','las-r/micro'],'minicat':['MiniCat','drfperez/minicat'],'ponk':['Ponk','ponk11/Ponk-Programming-Language']}
def register(reg):
 for key,r,tests in [
 ('microlas','mrun.py',[('n = 7\nprint(n * 6)\n','42\n'),('func inc(x)\n return x + 1\nend\nprint(inc(4))\n','5\n')]),
 ('minicat','crun.py',[('(definir x 6)\n(escriure (* x 7))\n','42\n'),('(escriure (longitud (llista 1 2 3)))\n','3\n')]),
 ('ponk','prun.py',[('Let n be 6\nMultiply n by 7\nShow n\n','42\n'),('Repeat 2 times:\n  Show "go"\n','go\ngo\n')])]:
  reg(key,'python',['-B','/tools/pymmp23/'+r],tests+[(wrap[key]("a'b{c}\\d\n"),"a'b{c}\\d\n")],'github.com/'+labels[key][1])
