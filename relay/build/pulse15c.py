def doc(s):
    return '[1]\n[PFL1.0]\n[1] '+s+'\n[PFLEND]\n'
def emit(text):
    assert text.isascii()
    return doc(text.translate({91:'[[]',93:'[]]',10:'[ASCII:0A]',13:'[ASCII:0D]'}))
labels={'procfoot':['Procedural Footnote Language','PFL document evaluation / CPython WASI']}
wrap={'procfoot':emit}
tests=[(doc('Hello, world!'),'Hello, world!'),(doc('[ADD:[SUB:50:10]:2]'),'42'),
('[1]\n[PFL1.0]\n[1:3] [INDEX:1][1]\n[PFLEND]\n','123'),
('[1][2][3]\n[PFL1.0]\n[1] [IF:[LT:7:9]:2:3]\n[2:1] yes\n[3:0:2] no\n[PFLEND]\n','yes'),
(emit('[1]:[]\n\t'),'[1]:[]\n\t')]
def register(reg):
    reg('procfoot','python',['-B','/tools/pulse15c/pfl.py'],tests,'esolangs.org/w/index.php?title=Procedural_Footnote_Language&oldid=54963')
