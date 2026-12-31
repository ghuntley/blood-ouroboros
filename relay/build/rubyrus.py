def ruspea(s):
 assert s.endswith('\n') and not s.endswith('\n\n') and 'RUSPEA_Q' not in s
 return '(puts (. "'+s[:-1].replace('"','RUSPEA_Q')+'" gsub "RUSPEA_Q" (. 34 chr)))\n'
wrap={'ruspea':ruspea}
labels={'ruspea':['Ruspea','mistersourcerer/ruspea']}
def register(reg):
 reg('ruspea','ruby',['--disable-gems','/tools/rubyrus/main.rb'],[('(puts (* 6 7))','42\n'),('(def plus1 (fn [n] (+ n 1))) (puts (plus1 10))','11\n'),(ruspea('a"b\\c🐍\n'),'a"b\\c🐍\n')],'github.com/mistersourcerer/ruspea')
