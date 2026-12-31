import re
def rpl(s):
 assert s.isascii()
 return '"" '+' '.join((str(ord(x))+' CHR +' if x in ('"','\n') else '"'+x+'" +') for x in re.split(r'(["\n])',s) if x)+'\n'
def noir(s):
 assert s.endswith('\n')
 h='#'
 while '"'+h in s:h+='#'
 return 'fn main() { let message = r'+h+'"'+s[:-1]+'"'+h+'; println(message); }\n'
wrap={'rplhp':rpl,'noir':noir}
labels={'rplhp':['RPL','HP User RPL direct-entry subset / QuickJS'],'noir':['Noir','Noir scalar and string subset / QuickJS']}
tests={'rplhp':[('6 DUP SQ +','42'),('"abcdef" 2 4 SUB 33 CHR +','bcd!'),('5 3 SWAP -','-2')],
'noir':[('fn main() { let mut x = 7; x = x * 6; assert(x == 42); println(x); }','42\n'),('fn main() { let msg = r#"say "hi""#; println(msg); }','say "hi"\n'),('fn main() { let x = 1 + 3 * 4; println(x); }','13\n')]}
def register(reg):
 for k,ref in [('rplhp','en.wikipedia.org/wiki/RPL_(programming_language)'),('noir','noir-lang.org/docs/language/data_types/strings')]:
  reg(k,'qjs',['--std','--script','/tools/orbit33a.js',k],tests[k],ref)
