lead='You have no right to talk about '
def say(s):
 assert s.startswith('"') and s.endswith('"')
 return lead+'Alternative title: '+s
wrap={'haterscript':say}
labels={'haterscript':['HaterScript','ConnerArdman/HaterScript / QuickJS']}
tests=[(lead+'Why would you ever think to do I count 6 mistakes with I count 7 mistakes','42'),(lead+'nerddd','3')]
def register(reg):
 reg('haterscript','qjs',['--std','--script','/tools/teamjsmineehe-haterscript.js'],tests,'github.com/ConnerArdman/HaterScript/tree/9d1fac18cf228c2f5b3639d6c49795517b6442bc')
