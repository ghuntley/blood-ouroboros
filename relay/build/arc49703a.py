import re,json
initial='thequickbrownfoxjumpsoverthelazydog'
def touch(s):
 return 'action main() { '+json.dumps(s).replace(')',r'\u0029')+' →post_to_wall; }\n'
class BlipSource(str):pass
def text(s):
 assert s and not s[0].isdigit()
 return 't'+str(len(s))+s
def field(d):return text('`22'+d)
def blip(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 a,b=s[:-1].split('`22__INSERT_TABLE__')
 return BlipSource('++'+text(a)+'__INSERT_TABLE__'+text(b))
def algae(s):
 assert isinstance(s,BlipSource)
 a,b=s.split('__INSERT_TABLE__')
 return 'x="`22__INSERT_TABLE__"; v=dice(x); printf ("%st%d%s%s"; '+json.dumps(a,ensure_ascii=False)+'; v.ne; x; '+json.dumps(b,ensure_ascii=False)+');'
def eod(s):
 a,b,c,d=s.split(')')
 return initial+' ('+a+') abcdea\nabcdea ()'+b+') abcda\nabcda ()'+c+') abca\nabca ()'+d+') a'
def montana(s):return 'protest('+json.dumps(s)+')'
def teg(s):
 return 'f(i:0){'+re.sub(r'[][{}<>=:;?()\x60]',lambda m:'[`%d`]'%ord(m[0]),s)+'}'
wrap=dict(blip03=blip,teg03=teg,montana03=montana,eoderm03=eod,algae03=algae,touchdev03=touch)
wiki='https://esolangs.org/w/index.php?title='
controls={
'blip03':('Blip','Prefix values and operations','https://github.com/PiggyPigCute/blip/blob/10e0ccf5de23a802af16622c9494ada65240ba59/blip.py',[('+n20n22','42\n'),('+t2Hit1!','Hi!\n'),('++t1At3`22t1b','A`22b\n'),('_n6','-6\n')]),
'teg03':('Teg','For loops, character conversion and arithmetic',wiki+'Teg&oldid=68204',[('f(i:2){[i]}','012'),('f(i:4,0,-2){[i+1]}','531'),('[`65`]','A')]),
'montana03':('The maniacs in Montana','Tape, loops, protest and scuba',wiki+'The_maniacs_in_Montana&oldid=116238',[('protest()','BRING BACK TIKTOK'),('canada '*65+'LIGHT THE CITIES ON FIRE!!!!!!!!!!!!!!','A'),('canada canada use tiktok[ protest("x") wyoming ]','xx'),('scuba EAT THE GOVERNMENT!!!!!!!!!!!!!!!!!!!!!!!!!!!! protest()','')]),
'eoderm03':('Eodermdrome','Graph rewrite and output rules',wiki+'Eodermdrome&oldid=144951',[(initial+' (one) abca abca (two) a','onetwo'),('abca (no) a',''),(initial+' abcd xy (!) x','!!!')]),
'algae03':('Algae','Vectors, indexing, arithmetic and printf','https://algae.sourceforge.net/algae_6.html',[('printf ("%d";6*7);','42'),('v=7,8,9; printf ("%d"; v[2]);','8'),('v=1:6; printf ("%d";v.ne);','6')]),
'touchdev03':('TouchDevelop','Main action, assignment, expression and wall','https://github.com/Microsoft/TouchDevelop/blob/c0797dd54d1107bbef4e9f7f58e9723ee68ad7b3/generated/scripts.cache',[('action main() { $a := 7; $a * 6 →post_to_wall; }','42'),('action main() {"Hi" ∥ "!" →post_to_wall;}','Hi!'),('action main(){1+2 →post_to_wall;}','3')])}
labels={k:[n,d+' subset / CPython WASI'] for k,(n,d,u,t) in controls.items()}
def register(reg):
 for k,(n,d,url,cases) in controls.items():reg(k,'python',['-B','/tools/arc49703a.py',k],cases,url)
