prefix='#include "aldor"\n#include "aldorio"\n'
def aldor(s):
 assert s.isascii() and '\r' not in s and '\t' not in s
 slot='__INSERT_TABLE__'
 def quoted(line):
  return '"'+slot.join(a.replace('_','__').replace('"','_"') for a in line.split(slot))+'"'
 return prefix+'stdout << '+' << newline << '.join(quoted(l) for l in s.split('\n'))+';\n'
wrap={'aldor':aldor}
labels={'aldor':['Aldor','Aldor stdout and Integer expression subset / CPython WASI']}
controls=[(prefix+'import from Integer;\nx: Integer := 6;\nstdout << x * 7 << newline;\n','42\n'),(prefix+'import from Integer;\nn: Integer := 4;\nn := n + 6;\nstdout << "n=" << n << newline << n - 1;\n','n=10\n9'),(aldor('u_ v"Q\nX'),'u_ v"Q\nX')]
def register(reg):
 reg('aldor','python',['-B','/tools/atlas42b/aldor.py'],controls,'github.com/aldorlang/aldor')
