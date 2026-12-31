import json
def stroom(s):
 assert s.isascii() and '\0' not in s
 if s.endswith('\n'):return 'start {\nvar tekst <- '+json.dumps(s[:-1])+'\nschrijf(tekst)\n}\n'
 return 'start {\nvar tekst <- '+json.dumps(s)+'\nschrijfZE(tekst)\n}\n'
wrap={'stroom':stroom}
labels={'stroom':['Stroom','Local Stroom control-flow evaluator / CPython WASI']}
def register(reg):
 reg('stroom','python',['-B','/tools/atlas35c/stroom.py'],[
 ('start { var teller <- 1 zolang (teller <= 5) { schrijfZE(teller) teller <- teller + 1 } }','12345'),
 ('start { voor (i in 1..6) { als (i % 2 is 0) { schrijf("even " + i) } } }','even 2\neven 4\neven 6\n'),
 ('start { var n <- 7 als (n < 5) { schrijf("low") } andersAls (n is 7) { schrijfZE(n * 6) } anders { schrijf("high") } }','42'),
 ('start { var som <- 0 voor (getal in [2,4,8]) { som <- som + getal } schrijfZE(som) }','14'),
 (stroom('Hi!\n"quoted"'),'Hi!\n"quoted"')],'esolangs.org/w/index.php?title=Stroom&oldid=189044')
bad=['start { schrijfZE(n) }','start { var x <- 0 x <- "type error" }','start { zolang 3 }']
