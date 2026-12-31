def main(body):return 'function main() { '+body+' }\n'
def enc(s):
 assert s.count('\n')==1 and s.endswith('\n') and '"' not in s and '{}' not in s
 return main('console.assert(1u32 + 2u32 == 3u32); console.log("'+s[:-1]+'");')
wrap={'leo19':enc}
labels={'leo19':['Leo','Leo 1.1.8 typed locals, expressions and console / CPython WASI']}
reject={'leo19':main('console.log("{}");')}
def dyn(d,k):return d
def register(reg):
 reg('leo19','python',['-B','/tools/sky58019b/main.py'],[
 (main('let ok: bool = true; console.log("{}", ok);'),"true\n"),
 (main('console.assert(6u32 * 7u32 == 42u32); console.log("ok");'),"ok\n"),
 (main('let n: u32 = 4u32; console.log("a={} b={}", n == 5u32, 1u32 + 2u32 * n == 9u32);'),"a=false b=true\n")],
 'github.com/ProvableHQ/leo/tree/0d907bbb2666e6dedd13b967683f6b8c06c86e90')
