def emit(s):
 assert s.endswith('\n') and len(s)>1 and not s.startswith('#') and len(s[:-1].split())==1 and s[:-1]==s.strip()
 return 'new text set text '+s[:-1]+' print #text stop\n'
labels={'realscript':['REALScript','Independent base REALScript interpreter / CPython WASI']}
wrap={'realscript':emit}
controls=[
 ('new word set word abc new head letter head #word print #head print #word','a\nbc\n'),
 ('new x if #x 0 ok print fail stop !label ok print pass','pass\n'),
 ('new s set s ABC; new c !label again letter c #s if #c ; end print #c goto again !label end stop','A\nB\nC\n'),
 ('new s new d set s 5 set d #s set s 7 print #d','5\n'),
 (emit("!test%42\n"),"!test%42\n")]
def register(reg):reg('realscript','python',['-B','/tools/comet14c/real.py'],controls,'esolangs.org/w/index.php?title=REALScript&oldid=96570')

"""Emit SaSH as two lines so REALScript can write one lexical token per print."""
def sash(s):
    assert s.endswith('\n') and len(s.split())==1 and '"' not in s and s.strip()==s[:-1]
    return s[:-1]+'\nprint\n'
def emit_sash(s):
    text, op, end=s.split('\n')
    assert op=='print' and not end and not text.startswith('#') and len(text.split())==1
    return 'new text set text '+text+' print #text print print stop\n'
wrap={'sash13':sash,'realscript':emit_sash}
