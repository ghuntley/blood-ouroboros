from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def zaban(s):
 assert '"' not in s
 return 'shuru\n'+''.join('likho "'+x+'"\n' for x in s.split('\n'))+'khatam\n'
wrap={
 'cao':lambda s:'喊话（'+q(s)+'）\n',
 'nyx':lambda s:q(s)+' |> print\n',
 'yap':lambda s:'spill('+q(s)+')\n',
 'zaban':zaban,
 'algor':lambda s:'yaz('+q(lf(s))+')\n',
 'tel':lambda s:'print('+q(lf(s)).replace('{','\\{').replace('}','\\}')+')\n',
 'sanskrit':lambda s:'मुद्रण('+q(lf(s))+');\n',
 'lipi':lambda s:'print('+q(lf(s))+');\n',
}
rows=[
 ('cao','CaoLang','caolang','github.com/EnochZheng1/caolang',('喊话（6*7）','42'),('喊话("a" + "b")','ab')),
 ('nyx','Nyx','nyx-lang','npmjs.com/package/nyx-lang',('print(6 * 7)','42'),('"test" |> print','test')),
 ('yap','YapLang','yaplang','github.com/xOAviOx/yap-lang',('spill(6 * 7)','42'),('spill("a" + "b")','ab')),
 ('zaban','Zaban','zaban-lang','github.com/JAWAD-ASGHAR/zaban-language',('shuru\nlikho 6 * 7\nkhatam','42'),('shuru\nlikho "a" + "b"\nkhatam','ab')),
 ('algor','ALGOR','@enestaha/algor','github.com/enestahayondem/Algor',('yaz(6 * 7)','42\n'),('sayi a = 3\nyaz(a+4)','7\n')),
 ('tel','Tel','@codebam/tel','github.com/codebam/tel',('print(6 * 7)','42\n'),('print("hi")','hi\n')),
 ('sanskrit','Sanskrit','sanskrit-lang','github.com/sh20raj/sanskrit',('मुद्रण(6*7);','42\n'),('मुद्रण("ab"+"cd");','abcd\n')),
 ('lipi','Lipi','lipi-script','github.com/therajarshichakraborty/lipi',('print(6*7);','42\n'),('print([1,2,3].map(x => x*x));','[1, 4, 9]\n')),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'qjs',['--std','--script','/tools/teamjsd-'+n+'.js'],[a,b],url)
