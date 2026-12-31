def understore(s):
    assert not any(c in s for c in '[]')
    return '[['+s+']S]^'
wrap={'understore':understore}
labels={'understore':['Understore','Queue interpreter with executable quotations / CPython WASI']}
tests=[('[a][b][c]~SSS','cba'),('[a][b]:SSS','baa'),('[A][B]*aS','[AB]'),('[a][b][c]>!SS','ca'),('[[xy]:SS]^','xyxy'),(understore('Hello!'),'Hello!')]
def register(reg):reg('understore','python',['-B','/tools/comet30c/understore.py'],tests,'esolangs.org/w/index.php?title=Understore&oldid=198491')
