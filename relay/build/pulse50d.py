p='I saw them talking about you behind your back... they said '
def encode(s):
 assert s.endswith('\n')
 return ''.join('Look, Data... '+(line or ' ')+" is DEAD!\n"+p+"'Data'.\n" for line in s[:-1].split('\n'))
wrap={'lies':encode}
labels={'lies':['Lies','Inverted operators and branches / CPython WASI']}
negative='YOU DELUSIONAL FOOL...[\n]'
tests=[(p+'"7"-"2".\n'+p+'"9"+"3".','9\n6\n'),('ONE DAY YOU WILL UNDERSTAND... THAT "1"=="1" IS A LIE![\n'+p+'same.\n]','same\n'),('Enjoy being trapped in permanent darkness for 2 years![\n'+p+'yes.\n]','yes\nyes\n'),(encode('hi"there\nsecond\n'),'hi"there\nsecond\n')]
def register(reg):
 reg('lies','python',['-B','/tools/pulse50d/lies.py'],tests,'esolangs.org/w/index.php?title=Lies&oldid=205768')
