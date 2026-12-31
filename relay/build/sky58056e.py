import sun56035a as n,tinyfour
prefix='@()*'+''.join('*' if i in [47,95] else '@(#())' for i in range(1,102))
wait='[#(#())>#()|*]'
def unit(i):
 if i>=103:u='**'+wait+'*'*(i-103)
 elif i>=96:u='*'+wait+'*'+wait+'*'*(i-96)
 elif i>=48:u='*'+wait+'*'*(i-48)
 else:u='*'*i
 return '@()'+u+'$(#())'
def source(s):return n.stage(s,unit,prefix,'\n')
def dynamic(d):return n.encode(d,unit)
def incoming(v):
 body,rules=n.pack(v)
 return 'let s = r"'+prefix+body+'"\n'+''.join('$s = $s.replace_all(r"'+a+'",r"'+b+'")\n' for a,b in rules)+'echo $s\n'
hosts={'hulo':incoming}
wrap={'cg58056':source}
labels={'cg58056':['Codeglass','Elapsed clocks, reset, nested indexing and loops / C WASI']}
tests={'cg58056':[('*'*65+'$(#())','A'),('*'*66+'$(#())@()*$(#())','B\x01'),('@()*@(#())*$(#())','\x03'),(prefix+''.join(map(unit,map(ord,'&09abgi'))),'&09abgi')]}
bad={'cg58056':'[##'}
def register(reg):
 def override(k,v,args,t,r):
  if k=='hulo':
   reg(k,v,['-B','/tools/sky58056e.py'],t+[('let s = r"xx"\n$s = $s.replace_all(r"x",r"abc")\necho $s','abcabc\n')],r)
 tinyfour.register(override)
 reg('cg58056','sky58056e',[],tests['cg58056'],'esolangs.org/w/index.php?title=Codeglass&oldid=164430')
