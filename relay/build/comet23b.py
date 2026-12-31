import json
def encode(s):
 q=lambda x:json.dumps(x,ensure_ascii=False)
 mark=next((x for x in '~@!$%^|{}[]()?;,:<>#&=+*-/_\t' if x not in s),None)
 if mark and '\\' in s:
  text=q(s.replace(chr(92),mark))
  if mark==chr(9):text=text.replace(chr(92)+'t',chr(9))
  return ':- split_string('+text+','+q(mark)+',"",L), join_string(L,'+q('\\')+',S), (foreach(X,[S]) do write(X)).\n'
 return ':- (foreach(X,['+q(s)+']) do write(X)).\n'
wrap={'eclipseclp':encode}
labels={'eclipseclp':['ECLiPSe','ECLiPSe logical loops, arithmetic and string predicates / CPython WASI']}
controls=[(':- (foreach(X,[1,2,3]) do writeln(X)).','1\n2\n3\n'),(':- (for(I,1,4) do Y is I * I, writeln(Y)).','1\n4\n9\n16\n'),(':- split_string("/usr/local", "/", "", L), join_string(L, ":", S), write(S).',':usr:local'),(encode('Y\\z\\\\x"\n'),'Y\\z\\\\x"\n')]
def register(reg):
 reg('eclipseclp','python',['-B','/tools/comet23b.py'],controls,'eclipseclp.org/doc/bips/kernel/control/do-2.html')
