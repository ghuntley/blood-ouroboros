def mystic52(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return "WriteLn ('"+s[:-1].replace("'","''")+"')\n"
wrap={'mystic52':mystic52}
labels={'mystic52':['Mystic Programming Language','Original MPL variables and counted loops subset / CPython WASI']}
controls=[("Var A : Byte\nFor A := 3 DownTo 1 Do\nWriteLn (A)","3\n2\n1\n"),("Var S : String = 'Oo'\nS:=S+S\nWriteLn (S)","OoOo\n"),(mystic52("It's true\n"),"It's true\n")]
negative='WriteLn (Missing)'
def register(reg):reg('mystic52','python',['-B','/tools/spire48652d/run.py'],controls,'wiki.mysticbbs.com/doku.php?id=mpl')
