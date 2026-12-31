def main(body):
    return 'fn main() { '+body+' }\n'
def zenc(s):
    assert s.isascii()
    body=s.replace('\\','\\\\').replace('"','\\"').replace('{','{{').replace('}','}}').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
    return main('for _ in 0..<1 { print "'+body+'"; }')
wrap={'zenc':zenc}
labels={'zenc':['Zen C','Zen C indexed ranges, unless and interpolation subset / CPython WASI']}
tests=[
 (main('let total = 0; for i in 1..=6 { total += i * 2; } println "sum = {total}";'),'sum = 42\n'),
 (main('for i, n in 8..0 step -2 { print "{i}:{n} "; }'),'0:8 1:6 2:4 3:2 '),
 (main('for n in 0..4 { unless n == 2 { print "{n}"; } }'),'013'),
 (zenc('"x"\\y\n{n}\t%\n'),'"x"\\y\n{n}\t%\n')]
def register(reg):
    reg('zenc','python',['-B','/tools/orbit03b/zen.py'],tests,'docs.zenc-lang.org/tour/05-control-flow/')
