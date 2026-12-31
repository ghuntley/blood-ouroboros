def tinyarabic(s):
 assert s.endswith('\n')
 pieces=[]
 for i,t in enumerate(s[:-1].split('"')):
  if i:pieces.append("'"+chr(34)+"'")
  if t:pieces.append('"'+t+'"')
 return 'اكتب '+' + '.join(pieces)+'\n'
wrap={'tinyarabic':tinyarabic}
labels={'tinyarabic':['TinyInterpreter (Arabic)','najm07/TinyArabicInterpreter']}
def register(reg):
 reg('tinyarabic','python',['-B','/tools/goteampyqtu/tinyarabic.py'],[('اكتب 6 * 7','42\n'),('اذا 5 > 2 اكتب "كبير"','كبير\n'),(tinyarabic('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/najm07/TinyArabicInterpreter')
 reg('sathi','python',['-B','/tools/goteampyqtu/sathirun.py'],[('sathi yo ho n = 6\nsathi bhana n * 7','42\n'),('sathi dohorau 2 choti\nsathi bhana "ok"','ok\nok\n'),(sathi('اكتب "ab"\n'),'اكتب "ab"\n')],'github.com/nirajang20/Sathi-Language')
def sathi(s):
 assert s.endswith('\n')
 return 'sathi bhana '+ascii(s[:-1])+'\n'
wrap['sathi']=sathi
labels['sathi']=['Sathi','nirajang20/Sathi-Language']
