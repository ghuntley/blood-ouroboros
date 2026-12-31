def vurl(s):
    assert '"' not in s and s.endswith('\n')
    return ''.join('set msg "'+line+'"\nprint [msg]\n' for line in s[:-1].split('\n'))
wrap={'vurl':vurl}
labels={'vurl':['Vurl','Original Vurl commands and loops / Python WASI']}
tests=[('set x 1\nwhile (lt [x] 4)\n print (mul [x] [x])\n set x (add [x] 1)\nend\n','1\n4\n9\n'),('set xs (list a b)\npush xs c\nprint (join (pop xs) (index xs 1))\n','ca\n'),('if (eq (add 2 3) 5)\nprint (substr abcde 2 4)\nend\n','bcd\n')]
def register(reg):
    reg('vurl','python',['-B','/tools/atlas34b/vurl.py'],tests,'esolangs.org/w/index.php?title=Vurl&oldid=98597')
