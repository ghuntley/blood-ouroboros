import json,re

def bel(s):
    assert s.isascii() and '\r' not in s
    def quote(x):
        return '"'+x.replace('\\','\\\\').replace('"','\\"')+'"'
    return '(pr '+' \\lf '.join(map(quote,s.split('\n'))).removesuffix(' ""')+')\n'

def jsligo(s):
    return 'String.concat('+json.dumps('')+', '+' + '.join(json.dumps(t) if t in ('`','\n') else '`'+t+'`' for t in re.split('([`\n])',s) if t)+')'

def alaska(s):
    assert s.isascii()
    args=['Chr('+str(ord(t))+')' if t in ("'",'\n','\r') else "'"+t+"'" for t in re.split("(['\n\r])",s) if t]
    return 'PROCEDURE Main()\n   QQOut('+' + '.join(args)+')\nRETURN\n'

wrap={'belpg':bel,'ligolang':jsligo,'alaskaxpp':alaska}
labels={'belpg':['Bel','Paul Graham Bel list and closure subset / Python WASI'],
        'ligolang':['LigoLANG','JsLIGO string and nat expression subset / Python WASI'],
        'alaskaxpp':['XBase++','Alaska Xbase++ console procedure subset / Python WASI']}
refs={'belpg':'paulgraham.com/bel.html','ligolang':'ligolang.org/docs/data-types/strings/',
      'alaskaxpp':'doc.alaska-software.com/v3/content/fdc_xppfcref_qout_pipe_qqout.cxp'}
controls={
'belpg':[
('(pr (rev (append "ab" "cde")) \\sp (cut "abcde" 2 4))','edcba bcd'),
('(let f (fn (s) (snoc (cdr s) (car s))) (pr (f "abc")))','bca'),
('(pr (map (fn (s) (car s)) (list "red" "orange" "yellow")))','roy'),
('(pr (if (no nil) (cons \\A "BC") "wrong") \\lf)','ABC\n')],
'ligolang':[
('const s : string = "Al" + "ice"; String.sub(1n,3n,s)','lic'),
('const a : nat = String.length("ab"); String.concat(String.sub(0n,a,"test"),"!")','te!'),
('const g = (s : string) : string => s + s; g("ok")','okok'),
('String.concats(list(["hi",`\\n`,"there"]))','hi\\nthere')],
'alaskaxpp':[
('PROCEDURE Main()\nLOCAL s := "Hello"\nQQOut(Upper(Left(s,2)),Lower(Right(s,3)))\nRETURN','HE llo'),
('PROCEDURE Main()\nLOCAL s := Replicate("ABC",3)\ns := SubStr(s,3,4)\nQQOut(s+Chr(10))\nRETURN','CABC\n'),
('PROCEDURE Main()\nQOut(AllTrim(" ok "))\nQQOut(Chr(33))\nRETURN','\r\nok!')]}
negative={'belpg':'(pr (missing "a"))','ligolang':'String.sub(2n,4n,"abc")','alaskaxpp':'PROCEDURE Main()\nQQOut(missing)\nRETURN'}
def register(reg):
    for k in wrap:
        reg(k,'python',['-B','/tools/comet36a/'+k+'.py'],controls[k],refs[k])
