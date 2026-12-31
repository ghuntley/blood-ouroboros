def haggis(s):
    assert s.endswith('\n') and '"' not in s
    return 'DECLARE msg INITIALLY ""\n'+''.join('SET msg TO "'+line+'"\nSEND msg TO DISPLAY\n' for line in s[:-1].split('\n'))
wrap={'haggis':haggis}
labels={'haggis':['HAGGIS','Original HAGGIS scalar assignment subset / Python WASI']}
tests=[('DECLARE n INITIALLY 7\nSET n TO n * 6\nSEND n TO DISPLAY\n','42\n'),('DECLARE n INITIALLY 3\nSET n TO (n ^ 3) MOD 5\nSEND n TO DISPLAY\n','2\n'),('DECLARE x INITIALLY 14\nSET x TO x - 2 * 3\nSEND x TO DISPLAY\n','8\n')]
def register(reg):
    reg('haggis','python',['-B','/tools/orbit34b/haggis.py'],tests,'en.wikipedia.org/wiki/HAGGIS')
