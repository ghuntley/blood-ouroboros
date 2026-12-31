D='__INSERT_TABLE__'
def literal(s):return s.translate({k:chr(96)+chr(k) for k in range(128)})
def table(d):return d.translate({k:chr(96)+"'"+chr(96)+chr(k)+chr(96)+"/"+chr(96)+"." for k in range(128)})
def encode(s):return D.join(literal(x) for x in s.split(D))+'@'
controls=[('++++o','4'),('+++²~o','-10'),(';H++oⅩ@H','2\n'),(encode('a"b/.:\n'),'a"b/.:\n')]
bad='?'
# registered
wrap={'oaleph23':encode}
labels={'oaleph23':['O(א₀)','O(א₀) accumulator arithmetic, literal character output, skip and halt subset / CPython WASI']}
def register(reg):reg('oaleph23',"python",["-B","/tools/ivy50623d.py"],controls,'esolangs.org/w/index.php?title=O(%D7%90%E2%82%80)&oldid=151215')
