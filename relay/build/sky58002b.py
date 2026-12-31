def sepi(s):
 assert s.endswith('\n') and s.count('\n')==1 and '"' not in s and '\\' not in s and s[:-1].isprintable()
 return 'new w r : !string.end w!"'+s[:-1]+'" | r?x.printStringLn!x\n'
wrap={'sepi02':sepi}
labels={'sepi02':['sepi','Linear typed channel rendezvous with string or integer console endpoints / C WASI']}
refs={'sepi02':'www.dmi.unict.it/barba/PRINC-FUN-CONC/PROGRAMMI-TESTI/READING-MATERIAL/FrancoVasconcelosSePiByExample.pdf'}
bad={'sepi02':['new w r : !string.end w!333 | r?x.printString!x','new w r : !integer.end w!3 | w!6','new w r : !integer.end w!3 | r?x.printInteger!z']}
def sepi_tests(reg):
 reg('sepi02','sky58002b',['sepi02'],[('new w r : !integer.end w!2013 | r?x.printInteger!x','2013'),('new a b : !string.end b?line.printString!line | a!"sky"','sky'),('new s r : !integer.end r?k.printIntegerLn!k | s!42','42\n'),(sepi("hi there\n"),"hi there\n")],refs['sepi02'])
import json
def td(rows,tags):
 return json.dumps(['TileDotsFormat',len(rows[0]),len(rows),rows,tags],separators=(',',':'))+'\n'
def tiledots(s):
 assert s.endswith('\n') and s.isascii()
 return td(['alrn#'],['2,1:',s[:7],'3,1:',s[7:-1]])
wrap.update(tiledots02=tiledots)
labels.update(tiledots02=['TileDots','Native TileDotsFormat maps, directional track, tag strings and console / C WASI'])
refs.update(tiledots02='esolangs.org/w/index.php?title=TileDots&oldid=147600')
bad.update(tiledots02=[td(['aaln'],[]),td(['aln'],['9,1:','bad']),td(['aln'],[])])
def register(reg):
 sepi_tests(reg)
 reg('tiledots02','sky58002b',['tiledots02'],[(td(['aln#'],['2,1:','hello']),'hello\n'),(td(['algnrn'],['2,1:','a','5,1:','b']),'ab\n'),(td(['alf','##r','##n'],['2,1:','12','3,2:','34']),'1234\n'),(tiledots('testing "json"\n'),'testing "json"\n')],refs['tiledots02'])
