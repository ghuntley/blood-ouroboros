def moo(s):
 assert s.endswith('\n') and s.isascii() and all(c=='\n' or ' '<=c<='~' for c in s)
 return ''.join('notify(player, "'+line.replace('\\','\\\\').replace('"','\\"')+'");\n' for line in s[:-1].split('\n'))
wrap={'moo':moo}
labels={'moo':['MOO','MOO verb subset / CPython WASI']}
tests=[('a=0; for n in [1..6] a=a+2*n; endfor notify(player,tostr(a));\n','42\n'),('items={"Mo","o"}; if (length(items)==2) notify(player,items[1]+items[2]); else notify(player,"bad"); endif\n','Moo\n'),('for x in ({"alpha","beta"}) notify(player,tostr(x,":",length(x))); endfor\n','alpha:5\nbeta:4\n'),(moo('a"b\\c\n\nX\n'),'a"b\\c\n\nX\n')]
def register(reg):
 reg('moo','python',['-B','/tools/atlas09a/moo.py'],tests,'thxmoo.org/LambdaMoo_ProgMan-1.8.pdf')
