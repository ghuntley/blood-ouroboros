from pathlib import Path
import json
def somonscript(s):
 assert s.endswith('\n')
 return 'чоп('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'somonscript':somonscript}
rows=[('somonscript','SomonScript','somon',('функсия ҳисоб(а: рақам, б: рақам): рақам { бозгашт а*б; } чоп(ҳисоб(6,7));','42\n'),('тағ ном = "Дониёр"; чоп(ном + "!");','Дониёр!\n'),'чоп("broken);')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsmined/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsmined-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
