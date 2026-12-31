def staccato(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '34o'.join('"'+t+'"o' for t in s[:-1].split('"'))+'no\n'
wrap={'staccato':staccato}
labels={'staccato':['Staccato','Original stack interpreter / Python WASI']}
def register(reg):
 reg('staccato','python',['-B','/tools/orbit19d/main.py'],[
 ('[65 66 67]f{x}{o}no','ABC\n'),
 ('3{_}w{_p1-};','3\n2\n1\n'),
 ('0?{"true"p}{"false"p}','false\n'),
 ('[5 9 3]1@_+p','18\n'),
 ('"6 7 *p"~','42\n'),
 (staccato('what "is" this?\n'),'what "is" this?\n')
 ],'esolangs.org/w/index.php?title=Staccato&oldid=191880')
