import re,json
def livecode(s):
 key={'"':'quote','\n':'return','\r':'numToChar(13)','\t':'tab'}
 return 'write '+ ' & '.join(key.get(t,'"'+t+'"') for t in re.split('(["\n\r\t])',s) if t or not s)+' to stdout'
def yul(s):
 assert s.isascii()
 return 'object "R" { code { let n := datasize("p") datacopy(0,dataoffset("p"),n) return(0,n) } data "p" '+json.dumps(s)+' }'
wrap={'livecodescript':livecode,'yul':yul}
labels={'livecodescript':['LiveCode Script','LiveCode statements / Python WASI'],'yul':['Yul','Yul object and EVM memory subset / Python WASI']}
tests={'livecodescript':[('put 6*7 into n\nwrite "n=" & N & return to stdout','n=42\n'),('put "abc" into msg\nwrite toUpper(msg) && length(msg) to stdout','ABC 3'),(livecode('a"b\nx'),'a"b\nx')],
'yul':[('{ let x := mul(6,11) mstore8(4,sub(x,1)) mstore8(5,x) return(4,2) }','AB'),('object "A" { code { datacopy(3,add(dataoffset("x"),1),2) return(3,2) } data "x" "abc" }','bc'),(yul('A\n"\\'),'A\n"\\')]}
def register(reg):
 for name,ref in [('livecodescript','github.com/livecode/livecode/tree/develop/docs/dictionary'),('yul','docs.soliditylang.org/en/latest/yul.html')]:
  reg(name,'python',['-B','/tools/orbit32a/'+name+'.py'],tests[name],ref)
