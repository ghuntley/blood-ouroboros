import json
def app(body):
 return 'class Example { public static void main(String[] args) { '+body+' } }'
def atom(s):
 return app('String result = ""; atomic { result = '+json.dumps(s)+'; } System.out.print(result);')
def triple(s):
 return 'message[body->'+json.dumps(s)+']@news. FORALL X <- (message[body->X])@news.'
wrap={'triplesky47':triple,'atomsky47':atom}
labels={'triplesky47':['TRIPLE','Model-qualified RDF statements and conjunctive queries / CPython WASI'],'atomsky47':['Atomos','Typed Java statements with closed nested transactions / CPython WASI']}
negative={'triplesky47':'a[b->c]@m. FORALL X <- (a[b->Y])@m.','atomsky47':app('int n = 0; atomic { n = "oops"; } System.out.print(n);')}
def register(reg):
 reg('triplesky47','python',['-B','/tools/sky58047d/triple.py'],[
 ('a[name->"Ada"]@m. a[name->"Stan"]@n. FORALL X <- (a[name->X])@m.','Ada'),
 ('a[tag->t]@m. b[tag->u]@m. FORALL X <- (X[tag->u])@m.','b'),
 ('a[next->b]@m. b[name->"end"]@m. FORALL X,Y <- (a[next->X] AND X[name->Y])@m.','b\tend'),
 ('a[p->b]@m. FORALL X <- (X[p->c])@m.','')],'archives.iw3c2.org/www2004/proceedings/docs/2p170.pdf')
 reg('atomsky47','python',['-B','/tools/sky58047d/atom.py'],[
 (app('int n = 6; atomic { n = n * 7; } System.out.print(n);'),'42'),
 (app('int i = 0; atomic { i++; atomic { i++; } i = i + 8; } System.out.print(i);'),'10'),
 (app('String s = "X"; atomic { s = s + "Y"; } atomic { s = s + s; } System.out.print(s);'),'XYXY'),
 (atom('a"b\nc'),'a"b\nc')],'csl.stanford.edu/~christos/publications/2006.atomos.pldi.pdf')
