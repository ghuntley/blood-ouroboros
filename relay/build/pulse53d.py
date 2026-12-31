import json
def encode(s):
 return 'Z = '+json.dumps(s,ensure_ascii=True)+'; p Z; e;\n'
wrap={'tewnlswac':encode}
labels={'tewnlswac':['TEWNLSWAC','Independent expression and control-flow subset / CPython WASI']}
negative='g absent;'
def register(reg):
 reg('tewnlswac','python',['-B','/tools/pulse53d/run.py'],[('B = 3; loop: p B; B = B - 1; (B) { g loop; }','321'),('A = 2; c dbl; (A = 4) {p A + 3;} e; dbl: A = A * 2; r;','7'),(encode('a"b\n'),'a"b\n')],'esolangs.org/w/index.php?title=TEWNLSWAC&oldid=53110')
