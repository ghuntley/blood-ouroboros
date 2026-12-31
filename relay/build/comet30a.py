POP='So is your face.'
def face(s):
    assert s.endswith('\n') and '\r' not in s
    lines=s[:-1].split('\n')
    assert POP not in lines
    return '\n'.join(reversed(lines))+'\n'+(POP+'\n')*len(lines)
wrap={'soisyourface':face}
labels={'soisyourface':['So is your face.','Line stack interpreter / CPython WASI']}
tests=[('a\nb\n'+POP+'\n'+POP,'b\na\n'),('first\nsecond\n'+POP+'\nthird\n'+POP,'second\nthird\n'),('unused\n',''),(face('x\n\ny\n'),'x\n\ny\n')]
def register(reg):reg('soisyourface','python',['-B','/tools/comet30a/face.py'],tests,'esolangs.org/w/index.php?title=So_is_your_face.&oldid=112564')
