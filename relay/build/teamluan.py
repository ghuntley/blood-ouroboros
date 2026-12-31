def tpscript(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '  ' not in s and ';' not in s and '$space' not in s
 return 'logtxt '+s
def lunar(s):
 t=s.replace('\\','\\\\').replace("'","\\039").replace('"','\\034').replace('\n','\\010').replace('\r','\\013')
 t=t.replace(' ','\\032').replace(';','\\059').replace('$','\\036')
 return "local payload: string = '"+t+"' io.write(payload)\n"
def esohype(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('display "'+x+'" please\n' for x in s[:-1].split('\n'))
def bantas(s):
 assert s.endswith('\n')
 return ''.join('??,"'+x+'"\n' if x!='"' else '??,"""\n' for x in __import__('re').split('(")',s[:-1]) if x)+'?,\n'
wrap={'tpscript':tpscript,'lunartyped':lunar,'esohype':esohype,'bantas':bantas}
labels={'tpscript':['TPScript','headsmasher8557/tpscript'],'lunartyped':['Lunar (lunarlang)','lunarlang/lunar'],'esohype':['EsoHype','solarcosmic/EsoHype'],'bantas':['Bantas','muthym/BantasWeb']}
def register(reg):
 for n,a,b in [
 ('tpscript',('add x 6;mul x 7;log x','42\n'),('setstr t hi world;logless t','hi world\n')),
 ('lunartyped',('local x: number = 6 print(x*7)','42\n'),('local function inc(x: number): number return x+1 end print(inc(7))','8\n')),
 ('esohype',('can x be 6 * 7 pls\ndisplay x please\n','42\n'),('can y be "ok" please\ndisplay y pls\n','ok\n')),
 ('bantas',('@,1\n<,40\n+,2\n?,@1\n','42\n'),('@,2\n<,7\n-,4\n?,@2\n','3\n'))]:
  reg(n,'lua',['/tools/teamluan/'+n+'.lua'],[a,b,(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
