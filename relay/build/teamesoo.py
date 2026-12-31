def heylo(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s
 return 'lol "'+s[:-1]+'"\n'
def borsch(s):
 assert s.endswith('\n')
 x=s[:-1].replace('\\','\\\\').replace("'",r'\x27').replace('"',r'\x22').replace('<',r'\x3c').replace('\n',r'\n').replace('\r',r'\r')
 return "<друк>'"+x+"'</друк>\n"
wrap={'heylo':heylo,'borsch':borsch}
labels={'heylo':['heylo','setuna-05/heylo'],'borsch':['BorschScript','Iced-Coded/BorschScript']}
def register(reg):
 reg('heylo','python',['-B','/tools/teamesoo/heylo/main.py'],[('bet x = 6\nlol x * 7\n','42\n'),('bet a = 0\nspam a < 3\nlol a\nbet a = a + 1\nfin\n','0\n1\n2\n')],'github.com/setuna-05/heylo/tree/6d527b7a543b2860be8caac2b10bff3061ded1a4')
 reg('borsch','python',['-B','/tools/teamesoo/main.py'],[('<змінна назва="x">6</змінна><друк>x*7</друк>','42\n'), (borsch("A'B\"<c>\n"), "A'B\"<c>\n")],'github.com/Iced-Coded/BorschScript/tree/f58dc8dec242c2910b6008890793a4a01e161d0b')
