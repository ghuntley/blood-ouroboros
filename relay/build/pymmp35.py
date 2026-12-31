def neetspeak(s):
 assert s.startswith('"') and s.endswith('"\n') and s.count('"')==2
 return 'main print('+s[:-1]+') end\n'
wrap={'neetspeak':neetspeak}
labels={'neetspeak':['Neetspeak','f4str/neetspeak']}
def register(reg):
 reg('neetspeak','python',['-B','/tools/pymmp35/run.py'],[('main print(6 * 7) end\n','42\n'),('main x := 5 print(x + 6) end\n','11\n'),(neetspeak('"hello"\n'),'"hello"\n')],'github.com/f4str/neetspeak')
