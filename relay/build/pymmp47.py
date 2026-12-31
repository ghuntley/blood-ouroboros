def myopl(s):
 assert s.endswith('\n') and '"' not in s and '\\' not in s
 return 'PRINT("'+s[:-1]+'")\n'
wrap={'myopl':myopl}
labels={'myopl':['MyOPL','ayush2005soumya/MyOPL-python']}
def register(reg):
 reg('myopl','python',['-B','/tools/pymmp47/run.py'],[('PRINT(6 * 7)\n','42\n'),('PRINT(TUPLE_GET((8,9), 1))\n','9\n'),(myopl("a'b\nx\n"),"a'b\nx\n")],'github.com/ayush2005soumya/MyOPL-python')
def whenlang(s):
 assert s.endswith('\n')
 import re
 terms=re.split("([\x22'\\\\\n\t])",s[:-1])
 body='+'.join('chr('+str(ord(t))+')' if i%2 else "'"+t+"'" for i,t in enumerate(terms) if t)
 return 'main:\n    print('+body+')\n    break\n'
