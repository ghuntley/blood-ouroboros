import json
D='__INSERT_TABLE__'
class Source(str):pass
def prog(s,orig):
 p=Source(s);p.orig=orig;return p
def table(s,n):
 if n=='dat41':return 'p*'.join(s)
 return ' '.join(map(str,s[::-1].encode('ascii')))
def dat(s):
 return prog('|*'+('p*'+D+'p*').join(table(x,'dat41') for x in s.split(D))+'p#',s)
def lang(s):
 if isinstance(s,Source):
  return '"|*" . '+json.dumps(s.orig)+' "" split "p*" join . "p#" .\n'
 return json.dumps(s)+' .\n'
def ft(s):
 return prog((' '+D+' ').join(table(x,'ft41') for x in s.split(D)[::-1]),s)
def oro(s):
 return prog('d = ()\nf = ('+s+') (d / f)',s.orig)
def gofer(s):
 tag=next(c for c in '^~!%?:@' if c not in s.orig)
 return "fixchar '"+tag+"' = chr 92\nfixchar x = x\n"+'main = appendChan stdout ("d = ()\\nf = (" ++ unwords (map (show . ord . fixchar) (reverse '+json.dumps(s.orig.replace(chr(92),tag))+')) ++ ") (d / f)") exit done\n'
def box(e):
 return 'box emit in (start :: int 32) out (done :: int 32, value :: string) match 0 -> (*, '+e+') ; stream screen to "std_out" ; wire emit (emit.done initially 0) (emit.start, screen) ;\n'
def hume(s):return box(json.dumps(s))
def asl(body):
 return 'DefinitionBlock ("", "SSDT", 2, "LOCAL", "TEXT", 1) { Method (_INI, 0) { '+body+' } }\n'
def acpi(s):return asl('Store ('+json.dumps(s)+', Debug)')
wrap=dict(iasl41=acpi,hume41=hume,gofer41=gofer,oro41=oro,ft41=ft,dat41=dat)
meta={
 'iasl41':('ASL','ACPI Source Language method and debug evaluator','github.com/acpica/acpica/blob/d7a70376ac5de36dfbc62502c65ecb0630a904b0/tests/aslts/doc/StoreCopyTestPrototype/gr1.asl'),
 'hume41':('Hume','Single feedback box and output stream','en.wikipedia.org/w/index.php?title=Hume_(programming_language)&oldid=1334974481'),
 'gofer41':('Gofer','Dialogue output and list composition','web.cecs.pdx.edu/~mpj/goferarc/gofer230b.tar.gz'),
 'oro41':('Oroogu','FIFO transfer loop and inclusive ranges','esolangs.org/w/index.php?title=Oroogu&oldid=91375'),
 'ft41':('Ftack','LIFO function machine with arithmetic','esolangs.org/w/index.php?title=Ftack&oldid=139708'),
 'dat41':('Dat','Tape mutation and jump interpreter','esolangs.org/w/index.php?title=Dat&oldid=160524')}
labels={k:[n,desc+' / CPython WASI'] for k,(n,desc,_) in meta.items()}
def dialog(x):return 'main = appendChan stdout ('+x+') exit done'
controls={
 'iasl41':[(asl('Store (Add (7, 3), Debug)'),'10'),(asl('Multiply (7, 6, Local0) Store (Local0, Debug)'),'42'),(asl('Store (Concatenate ("hi", "!"), Debug)'),'hi!')],
 'hume41':[(box('"yes" ++ "!"'),'yes!'),(box('(4 * 5) as string'),'20'),(box('(x + 2) as string').replace('match 0','match x').replace('initially 0','initially 7'),'9'),(box('"ok"').replace('initially 0','initially 1'),'')],
 'gofer41':[(dialog('show (6 * 7)'),'42'),(dialog('reverse "abc" ++ "!"'),'cba!'),(dialog('unwords (map (show . ord) "abc")'),'97 98 99')],
 'oro41':[('d = ()\nfoo = (1 2 3..7) (d / foo)','1 2 3 4 5 6 7'),('dest = (7)\na = (6 4) (dest / a)','7 6 4'),('d = ()\na = (4)\nb = (5 6) (a / b)\nx = (7 8) (d / x)','7 8')],
 'ft41':[('H 5 13 *','A'),('H 32 33 +','A'),('H 65 3 $','AAA'),('H 65 66 ~','AB')],
 'dat41':[('ab|+p-p#','ba'),('q|*Xp#','X'),('aaab|>p+<ap#','aaab')]}
bad=dict(iasl41=asl('Store (Local1, Debug)'),hume41=box('NotBound'),gofer41=dialog('unknown'),oro41='a = (2) (z / a)',ft41='H 2 +',dat41='a|p')
def register(reg):
 for k,(_,_,ref) in meta.items():reg(k,'python',['-B','/tools/ivy50641a/guest.py',k],controls[k],ref)
