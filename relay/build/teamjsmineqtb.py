import re
def toyah(s):
 assert s.endswith('\n')
 def lit(line):return '+'.join("'"+w+"'" if i%2==0 else '"'+w+'"' for i,w in enumerate(re.split("('+)",line)) if w) or "''"
 return ''.join("print("+lit(line)+");" for line in s[:-1].split('\n'))+'\n'
wrap={'toyah':toyah}
labels={'toyah':['ToyLang (Anurag Hazra)','anuraghazra/ToyLang / QuickJS']}
def register(reg):
 reg('toyah','qjs',['--std','--script','/tools/teamjsmineqtb-toyah.js'],[('def sq(x){return x*x;} print(sq(6));','36\n'),('let n=6; while(n>3){print(n); n=n-1;}','6\n5\n4\n')],'github.com/anuraghazra/ToyLang/tree/1906b6a26df2e3b697807676b4959395e99e4785')
