def fivemat(s):
 assert '\f' not in s and '↡' not in s
 return '~:[1\\f'+s.replace('\\','\\x5cx5c').replace('~','~~').replace('\n','~%')+'~;~?~]~\n'
wrap={'fivemat':fivemat}
labels={'fivemat':['5MAT','kg583/5MAT']}
def register(reg):
 reg('fivemat','python',['-B','/tools/minefive/run.py'],[('~:[A\\fHello~2%~;~?~]','Hello\n\n'),('~:[abc↡~3~!~;~?~]','~~~!'),(fivemat('a"b\\q~\nπ'),'a"b\\q~\nπ')],'github.com/kg583/5MAT/tree/b8715e9c0608b18a1c46ed0ebe28c72b858a57ec')
