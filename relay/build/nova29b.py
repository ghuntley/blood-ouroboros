def encode(s):
    assert s.endswith('\n') and '\r' not in s and '\x00' not in s
    out=['[0,0]: v']
    for i,line in enumerate(s[:-1].split('\n'),1):
        marker='q9q'
        while marker in line:marker+='q'
        assert "'''" not in line and not line.endswith("'") and (len(line)-len(line.rstrip('\\')))%2==0
        literal="r'''"+line.replace('"',marker)+"'''"
        if '"' in line:literal+=".replace('"+marker+"',chr(34))"
        out.append('[%d,0]: print(%s)'%(i,literal))
    return '\n'.join(out)+'\n'
labels={'pycone':['Pycone','Local directional expression matrix / CPython WASI']}
wrap={'pycone':encode}
tests=[
('[0]: v\n[1,0]: print(7*6)\n[0,1]: print(1)\n','42\n'),
('[0,0]: if 2>3\n[0,1]: print(1)\n[0,2]: print(2)\n','2\n'),
('[0,0]: skip(2,1)\n[2,1]: <\n[2,0]: print(M[1,0]+2)\n[1,0]: 40','42\n'),
('[0,0]: print(10,end="!")\n[0,1]: v\n[1,1]: print(12)','10!12\n'),
(encode('a"b\\n!!\n\n'),'a"b\\n!!\n\n')]
def register(reg):
    reg('pycone','python',['-B','/tools/nova29b/main.py'],tests,'esolangs.org/w/index.php?title=Pycone&oldid=180875')
