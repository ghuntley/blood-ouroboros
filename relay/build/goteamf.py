from json import dumps as q
from goteamd import clean
def lf(s):
 assert s.endswith('\n') and '"' not in s
 return '"'+s[:-1]+'"'
wrap={
  'animal':lambda s:"roar '"+s[:-1]+"'" if s.endswith("\n") and "'" not in s else None,
 'odlang':lambda s:'karya aarambha() { lekha('+lf(s)+'); }',
 'duso':lambda s:clean(s).replace('\\u0022','\\x22')+'\n',
 'nitrogen':q,
 'reqproc':lambda s:'"io" import '+q(s)+' io.put',
 'stringlang':q,
 'stult':lambda s:'STD.IO.OUTPUT.WRITE('+q(s,ensure_ascii=False)+')',
}
rows=[
 ('animal','Animal','animal-lang/animal',('roar 40 meow 2','42\n'),('roar "Hi"','Hi\n')),
 ('odlang','OdLang','Sameetpatro/odlang',('karya aarambha() { lekha(6*7); }','42\n'),('karya aarambha() { lekha("Yo"); }','Yo\n')),
 ('duso','Duso','duso-org/duso',('6*7','42'),("'a'+'b'",'ab')),
 ('nitrogen','Nitrogen','nitrogen-lang/nitrogen',('6*7','42'),('"a"+"b"','ab')),
 ('reqproc','ReqProc','voidwyrm-2/reqproc',('"io" import 6 7 * io.putl','42\n'),('"io" import "Hi" io.put','Hi')),
 ('stringlang','Stringlang','skius/stringlang',('"ab"+"cd"','abcd'),('"abcdef"[2]','c')),
 ('stult','Stult','theTardigrade/stult',('STD.IO.OUTPUT.WRITE(6*7)','42'),('STD.IO.OUTPUT.WRITE("hello")','hello')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a,b in rows:reg(n,'goteamf'+n,[],[a,b],'github.com/'+url)
