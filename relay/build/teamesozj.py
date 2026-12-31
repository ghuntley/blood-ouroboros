import json
def tglyph(s):
 assert s.endswith('\n')
 text=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace(r'\"',r'\u0022').replace("'",r'\u0027')
 return "^'TA' '"+text+"' $ \n" 
wrap={'tglyph':tglyph}
labels={'tglyph':['T^ (T-Glyph)','tixonochekAscended/TGlyph']}
def register(reg):
 reg('tglyph','python',['-B','/tools/teamesozj/main.py'],[("^'TA' 'Hi'$",'Hi\n'),("^'TA' 'ab'^'TB' 'cd'$",'abcd'),(tglyph('a"b\'c\n'),'a"b\'c\n')],'github.com/tixonochekAscended/TGlyph/tree/680a438946ac7a327c577f037fa08b40bf0651fc')
