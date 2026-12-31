from pathlib import Path
import json
def paramno(s):
 assert s.endswith('\n') and '\r' not in s
 lines=s[:-1].split('\n')
 assert all(not l or l.endswith(' ') for l in lines)
 return 'FUNC MAIN\n'+''.join('PRINT\n'+('-TEXT '+l[:-1]+'\n' if l else '') for l in lines)+"// \n"
wrap={'paramno':paramno}
rows=[('paramno','ParamNO','paramno',('FUNC MAIN\nSET\n-NUMBER 41\n-NUMBER 41\nPLUSONE\n-41\nPRINT\n-VAR 41\n','42 \n'),('FUNC MAIN\nADDNEXTPRINT\n-TEXT A\nGO\n-finish\nFUNC finish\nPRINT\n-TEXT B\n','A B \n'),'FUNC MAIN\nGO\n-missing\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsminempf/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsminempf-'+pkg+'.js'],[a,b],pins[pkg].split('://')[1])
