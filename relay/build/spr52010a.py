import json
D='__INSERT_TABLE__'
def quoted(s):return '"'+s.replace('"','""')+'"'
def multi(s):return '["",'+quoted(s)+']\\[""]'
def ups(s):return 'copy outvar result, v:\nassign result, v.\nback.\ncopy x, '+quoted(s)+'.\nprint x.'
def llp(s):return "main :- (item('"+s.replace("'","''")+"') -<> item(X)), write(X)."
root='<rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#" xmlns:daml="http://www.w3.org/2001/10/daml+oil#" xmlns:rdfs="http://www.w3.org/2000/01/rdf-schema#" xmlns:x="urn:relay:">'
def graph(s,rels):
 return '\n'.join([root]+['<daml:DatatypeProperty rdf:about="urn:relay:'+a+'"><'+rel+' rdf:resource="urn:relay:'+b+'"/></daml:DatatypeProperty>' for a,rel,b in rels]+['<rdf:Description rdf:about="urn:relay:result"><x:data>'+s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')+'</x:data></rdf:Description>','</rdf:RDF>'])
def daml(s):return graph(s,[('output','daml:samePropertyAs','data')])
def chombit(s):return '.string $200 '+quoted(s)+'\nmove i:4, $100\nadd i:4, 256\ntrace i:4'
def dlx(s):
 return '.data\nargs: .word fmt,msg\nfmt: .asciiz "%s"\nmsg: .asciiz '+json.dumps(s)+'\n.text\naddi r14,r0,args\ntrap 5\ntrap 0'
def table(s):
 code=[]
 for start in range(0,len(s),16384):
  chunk=s[start:start+16384].encode('ascii');last=len(chunk)+15
  data=chunk.hex().upper().ljust((len(chunk)+7)//8*16,'0')
  code.extend('G@%04X'%(16+i//2)+data[i:i+16] for i in range(0,len(data),16))
  code.append('H@0000=000FOl@0000=%04Xw0000Mt@0000@0000=0001J!0000Rw0000'%last)
 return ''.join(code)
def ech(s):return D.join(table(part) for part in s.split(D))+'K'
wrap={'ech10':ech,'dlx10':dlx,'chombit10':chombit,'daml10':daml,'llp10':llp,'upsarch10':ups,'multism10':multi}
labels={};tests={};refs={}
def put(k,n,ref,desc,*samples):
 labels[k]=[n,desc+' subset / CPython WASI']
 refs[k]=ref;tests[k]=list(samples)
put('ech10','Echidna','github.com/lykaina/echidna','memory, arithmetic, indirect output and while loops',
 ('H @0001 =0040 Mt @0001 @0001 =0002 J @0001 K','B'),('Mv@0001=0008=0009J@0001K','H'),(ech('hello!\n'),'hello!\n'))
put('dlx10','DLX','www.cs.utexas.edu/~pingali/CS378/2011sp/lectures/DLX.pdf','integer registers, data labels and trap 5',
 (dlx('Hi\n'),'Hi\n'),('.data\na: .word f,0\nf: .asciiz "%d"\n.text\naddi r14,r0,a\naddi r3,r0,7\nadd r4,r3,r3\nsw 4(r14),r4\ntrap 5\ntrap 0','14'),
 ('.data\na: .word f,3\nf: .asciiz "item %d"\n.text\naddi r14,r0,a\ntrap 5\ntrap 0','item 3'))
put('chombit10','Chombit','www.hybrix.dev/docs/assembler/opcodes/trace','integer add, move, trace and string memory',
 ('move i:4, 10\nadd i:4, 11\ntrace i:4','21'),('trace 7\ntrace 33','733'),(chombit('Log'),'Log'))
put('daml10','DAML+OIL','www.w3.org/TR/2001/NOTE-daml+oil-reference-20011218','datatype property entailment',
 (daml('A&B'),'A&B'),(graph('z',[('data','rdfs:subPropertyOf','mid'),('mid','daml:samePropertyAs','output')]),'z'),
 (graph('no',[('output','rdfs:subPropertyOf','data')]),''))
put('llp10','LLP','cspsat.gitlab.io/llp/','linear resource introduction and unification',
 (llp('test'),'test'),('main :- (item(7) -<> item(X)), Y is X*6, write(Y), nl.','42\n'),
 ('main :- (p(3) -<> p(A)), (p(4) -<> p(B)), C is A+B, write(C).','7'))
put('upsarch10','Upsilon (Archived)','esolangs.org/w/index.php?title=Upsilon_(Archived)&oldid=127905','procedures and outvars',
 ('assign x, 3.\nprint x.','3'),('square outvar a, b:\nmultiply c, b, b.\nassign a, c.\nback.\nsquare n, 8.\nprint n.','64'),
 ('subtract x, 9, 4.\nprint x.','5'))
put('multism10','Multi-Set Manipulator/Smaller','esolangs.org/w/index.php?title=Multi-Set_Manipulator/Smaller&oldid=195001','ordered multiset algebra',
 ('[1,2,2,3]\\[2]','13'),('@[1,1,2]','3'),('[1,2]∪[1,3]','1213'),('["a","b","a"]∩["a"]','aa'))
negative='!bad'
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/spr52010a/run.py',k],tests[k],refs[k])
