def encode(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode().replace('\\\\',r'\x5c').replace('#',r'\x23').replace('"',r'\x22').replace('!',r'\x21')
 return '<rant>\nSCREAM "'+body+'"!!!\n</rant>\n'
wrap={'ragebang':encode}
labels={'ragebang':['RAGE!!!','Independent command translator / CPython WASI']}
t='ab"!!!\\cd\nnext\n'
def rant(s):return '<rant>\n'+s+'\n</rant>\n'
controls=[(rant('WHY DOES n MEAN THE SAME THING AS 41!!!\nSCREAM n+1!!!'),'42\n'),(rant('WHY WOULD YOU CREATE A FUNCTION CALLED add(a,b):!!!\n    SCREAM a+b!!!\nadd(8,9)!!!'),'17\n'),(rant('WHAT IF 1 MEANS THE SAME THING AS 0:!!!\n    SCREAM "bad"!!!\nWELL THEN I WILL:!!!\n    SCREAM "OK"!!!'),'OK\n'),(encode(t),t)]
def register(reg):
 reg('ragebang','python',['-B','/tools/orbit61b/ragebang.py'],controls,'esolangs.org/w/index.php?title=RAGE!!!&oldid=39757')
