import re
def swahili(s):
 assert s.endswith(' \n') and '\\' not in s and '\n' not in s[:-1]
 return 'andika("'+s[:-2].replace('"','\\"')+'")\n'
def amos(s):
 assert s.isascii()
 parts=re.findall(r'[^"\\\x00-\x1f]+|.',s,re.S)
 return 'Print '+''.join(('Chr$('+str(ord(p))+')' if p[0] in '"\\' or ord(p[0])<32 else '"'+p+'"')+';' for p in parts)+' \n'
wrap={'swahili':swahili,'amos':amos}
labels={'swahili':['Swahili','Upstream swahili-lang 0.10.2 / QuickJS'],'amos':['AMOS','AMOS BASIC string and numeric subset / CPython WASI']}
controls={
'swahili':[('wacha x = 7\nandika(x * 6)\n','42 \n'),('kwa i = 1 mpaka 4 {\nandika(i)\n}\n','1 \n2 \n3 \n'),('shughuli mara(x) {\n rudisha x * 2\n}\nandika(mara(12))\n','24 \n')],
'amos':[('A=64\nInc A\nPrint Chr$(A);Chr$(A+1)\n','AB\n'),('A$="Amos"\nPrint Upper$(A$);Lower$(A$)\n','AMOSamos\n'),('For I=1 To 3\nPrint Chr$(48+I);\nNext I\n','123'),(amos('q;"s"\\\n'),'q;"s"\\\n')]}
negative={'swahili':'andika(5 + )\n','amos':'Print Chr$(UNKNOWN)\n'}
def register(reg):
 reg('swahili','qjs',['--std','--script','/tools/nova35a-swahili.js'],controls['swahili'],'github.com/malcolmkiano/swahili')
 reg('amos','python',['-B','/tools/nova35a/amos.py'],controls['amos'],'amospromanual.dev/05-06-text.html')
