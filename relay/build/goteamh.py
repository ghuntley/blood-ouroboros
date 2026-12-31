from json import dumps as q
from goteamd import raw
def sq(s):
 assert "'" not in s
 return "'"+s+"'"
def wtf(s):
 assert s.endswith(' \n')
 return 'print('+q(s[:-2])+');\n'
def leal(s):
 return 'package app.main\nfunc main():\n    console.print('+q(s)+') \n'
wrap={
 'bell':lambda s:'(+ '+raw(s)+' "")',
 'gloob':lambda s:'print('+sq(s)+')\n',
 'dlite':lambda s:'printf("%s",'+q(s)+')',
 'leal':leal,
 'wet':lambda s:q(s)+' puts',
 'wtfscript':wtf,
}
rows=[
 ('bell','Bell','BranislavLazic/bell',('(* 6 7)','42'),('(+ "ab" "")','ab')),
 ('gloob','Gloob','ChristianDC13/gloob',('print(6*7)','42'),('println("Hello")','Hello\n')),
 ('dlite','DLiteScript','Dobefu/DLiteScript',('printf("%g",6*7)','42'),('printf("%s","Hi")','Hi')),
 ('leal','LealLang','LealLang/leallang',(leal('').replace('""','6*7'),'42'),(leal("Hi"),'Hi')),
 ('wet','Wet','Ktnuity/wet',('"ab" "cd" + puts','abcd'),('"Hello" puts','Hello')),
 ('wtfscript','WTFScript','danqzq/wtf-script',('print(6*7);','42 \n'),('print("Hello");','Hello \n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamh'+n,[],[a,b],'github.com/'+url)
wrap['kal']=lambda s:'std.out.puts '+q(s).replace("'",'\\x27')
def safe(s):
 return "'"+s.replace('\\','\\u005c').replace('\n','\\u000a').replace('\r','\\u000d').replace('\t','\\u0009').replace('"','\\u0022').replace("'",'\\u0027')+"'"
wrap['mathjs']=lambda s:"concat("+safe(s)+",'')"
