import re
def encode(s):
 return '\n'.join(('Reinfect %d persons\nCheck number of infections'%ord(k) if k in ('"', '\r','\n') else 'Print "'+k+'"') for k in re.split(r'(["\r\n])',s) if k)+'\n'
wrap={'weebasic':encode}
labels={'weebasic':['WeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeBasic','Independent WeeB control flow and output subset / CPython WASI']}
negative='If Number of Infections = 0 Then'
def register(reg):
 reg('weebasic','python',['-B','/tools/pulse53c/run.py'],[('Reinfect 3 persons\nWhile Number Of Infections > 0\nPrint\nDeinfect person\nEnd While','3 2 1 '),('Do\nInfect person\nLoop While Number of Infections < 65\nIf Number of Infections <> 65 Then\nPrint\nElse\nCheck number of infections\nEnd If','A'),(encode('a"b\n'),'a"b\n')],'esolangs.org/w/index.php?title=WeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeBasic&oldid=178465')
