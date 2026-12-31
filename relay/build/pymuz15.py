from goteaml import line
from json import dumps
def usagilang(s):return '우라 '+dumps(line(s),ensure_ascii=False)+'\n'
def wild(s):
 t=line(s)
 assert '\n' not in t and not t.startswith("'") and not t.endswith("'")
 return "Int main(){print('"+t+"');return 0;}\n"
def vee(s):
 t=line(s)
 assert chr(36)+'{' not in t and t.count(chr(96))<100
 return 'print('+chr(96)+t.replace(chr(96),chr(96)+'+"'+chr(96)+'"+'+chr(96))+chr(96)+')\n'
wrap={'usagilang':usagilang,'pywild':wild,'vee':vee}
labels={'usagilang':['UsagiLang','Lee-sangyul/UsagiLang'],'pywild':['Wild (WilDev)','WilDev-Studios/Wild'],'vee':['Vee','yjlo123/vee-lang']}
def register(reg):
 reg('usagilang','python',['-B','/tools/pymuz15/us.py'],[('푸루야 x = 6\n우라 x * 7\n','42\n'),('우라 "hello" + "!"\n','hello!\n'),(usagilang('a"b\n'),'a"b\n')],'github.com/Lee-sangyul/UsagiLang')
 reg('pywild','python',['-B','/tools/pymuz15/wi.py'],[('Int main(){print(6*7);return 0;}\n','42\n'),('Int main(){Int x = 12;print(x+3);return 0;}\n','15\n'),(wild("x'y\n"),"x'y\n")],'github.com/WilDev-Studios/Wild')
 reg('vee','python',['-B','/tools/pymuz15/vee/start.py'],[('print(6*7)\n','42\n'),('print("abc"+"def")\n','abcdef\n'),(vee("a`b\n"),"a`b\n")],'github.com/yjlo123/vee-lang')
