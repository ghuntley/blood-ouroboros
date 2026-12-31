import json
def program(body):return 'service { session Start() { '+body+' } }\n'
def convert(s,alphabet,before,after):
 return program('string x = '+json.dumps(s)+'; string a = '+json.dumps(alphabet)+'; int i; int j; string result = ""; for (i=0; i<|x|; i++) { for (j=0; a[j]!=x[i]; j++); result = result + '+json.dumps(before)+' + j + '+json.dumps(after)+'; } show (html) result;')
def big52(s):
 if hasattr(s,'source'):return convert(s.source,'\x01'*9+'\t\n'+'\x01'*2+'\r'+'\x01'*18+''.join(chr(i) for i in range(32,127)),'TERM IS ','\n')
 return program('show (html) '+json.dumps(s)+';')
wrap={'big52':big52}
labels={'big52':['BIGWIG','Session variables, string indexing, counted loops and show / CPython WASI']}
controls=[(program('int k; k++; k++; show (html) "n="+k;'),'n=2'),(convert('cba','abc','[',']'),'[2][1][0]'),(convert('0110','10','v',';'),'v1;v0;v0;v1;'),(big52('quote "'),'quote "')]
negative=program('show (html) missing;')
def register(reg):reg('big52','python',['-B','/tools/arc53852d/run.py'],controls,'www.brics.dk/RS/00/42/BRICS-RS-00-42.pdf')
