def tyrone(s):
 return "'"+s.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'")+"',msg!msg?\n"
wrap={'tyrone':tyrone}
labels={'tyrone':['Tyrone','nucular/tyrone / QuickJS']}
tests=[("hello,m!m?world",'helloworld'),("'a b'.",'ab')]
def register(reg):
 reg('tyrone','qjs',['--std','--script','/tools/teamjsmineqtm-tyrone.js'],tests,'github.com/nucular/tyrone/tree/543c44fcf88af4a750119e4208b2bc24c5ccf126')
