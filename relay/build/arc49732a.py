
def encode(s):
 assert s.endswith('\n') and '\r' not in s
 return 'Start\nSay '+s[:-1].replace('\n','\nSay ')+'\nEnd\n'
def ex(s):return 'Start\n'+s+'\nEnd\n'
controls=[(ex('Go to home\nEat apple\nEat pear\nTalk to Fred\nGet sheet from printer\nDraw Fred on sheet\nRead sheet'),'2\n'),(ex('Get a from printer\nGet b from printer\nDraw 6 on a\nDraw 7 on b\nDraw multiply onto a from a and b\nRead a'),'42\n'),(ex('Get x from printer\nDraw 7 on x\nCopy from x\nGo to restaurant\nEat soup\nDraw You on x\nRead x'),'8\n'),(encode('A\nB\n'),'A\nB\n')]
bad=[ex('Eat fish'),'Say hi\nEnd\n']

wrap={'lifelang32':encode}
labels={'lifelang32':['Lifelang','Life narrative and paper arithmetic subset / CPython WASI']}
def register(reg):
 reg('lifelang32','python',['-B','/tools/arc49732a/main.py'],controls,'esolangs.org/w/index.php?title=Lifelang&oldid=161343')
