from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
wrap={
 'checkmate':lambda s:'str main() {\nreturn '+q(s)+'\n}\n',
 'nybl':lambda s:'print('+q(lf(s))+')\n',
 'morrow':lambda s:'pub fn main() -> String { '+q(s)+' }',
 'hyprlang':lambda s:'$data = '+s+'\noutput = $data\n',
 'funct':lambda s:'let x = '+q(s)+'\nx',
 'locrian':lambda s:'string:concat('+q(s)+',"")',
 'velin':lambda s:'perform say('+q(s).replace('[','[[').replace(']',']]')+')\n',
}
rows=[
 ('checkmate','Checkmate','cme-api','github.com/cmengine/checkmate',('int main() {\nreturn 6 * 7\n}\n','42'),('str main() {\nstr s = "OK"\nreturn s\n}\n','OK')),
 ('nybl','Nybl','nybl-lang','github.com/stevepryde/nybl-lang',('print(6 * 7)','42\n'),('let x = "OK"\nprint(x)','OK\n')),
 ('morrow','Morrow','morrow-lang','github.com/morrow-lang/morrow',('pub fn main() -> Int { 6 * 7 }','42'),('pub fn main() -> String { "yes" }','yes')),
 ('hyprlang','Hyprlang','hyprlang','github.com/spinualexandru/hyprlang-rs',('output = {{6 * 7}}','42'),('$name = Hi\noutput = $name','Hi')),
 ('funct','Funct','funct','github.com/jimmyhmiller/funct',('6 * 7','42'),('let name = "world"\n"hello ${name}"','hello world')),
 ('locrian','Locrian','locrian','git.sr.ht/~aleksrutins/locrian',('num:mul(6,7)','42'),('string:concat("ab","cd")','abcd')),
 ('velin','Velin','velin','github.com/wsafight/velin',('perform say(6 * 7)\n','42'),('default name = "hi"\nperform say(name)\n','hi')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'teamrustf',[n],[a,b],url)

def locrian(s):
 # Split the printable representation of a quoted string expression to
 # get a double quote. This parser retains backslash escapes literally.
 assert '@@' not in s
 return """string:replace(\""""+s.replace('"','@@')+"""\","@@",string:replace(array:at(string:split(string:ify('"x"),"x"),1),")",""))"""
wrap['locrian']=locrian
