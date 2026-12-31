from json import dumps as q
def tables(s):
 return q({'0':{'Set':{'Table':'Output','Index':'0','*Value':{'Get':{'Table':'Global','Index':'text'}}}},'text':s},separators=(',',':'))+'\n'
def frtime(s):
 return '#lang frtime\n(define x (new-cell '+q(s)+'))\n(display (value-now x))'
def fcl(s):
 return 'read;\nmain:\nx := cons quote '+q(s)+' quote ();\nreturn hd x;'
def tomprog(code):
 return 'implementation class Main int main Array argv { '+code+' return 0; } end; implementation instance Main end;'
def tom(s):
 return tomprog('[[stdio out] print '+q(s)+'];')
def poly(s):return q(s)+' POLY Int DROP'
def squiggle(s):
 assert '\n' not in s and '~7[' not in s
 return '~4[a~7['+s+'\n~3[a'
def righght(s):return '!'+q(s)
wrap=dict(tbls37=tables,frtime37=frtime,fcl37=fcl,tomoop37=tom,poly37=poly,squig37=squiggle,righght37=righght)
def wiki(name,num):return 'esolangs.org/w/index.php?title='+name+'&oldid='+str(num)
lang='#lang frtime\n'
data={
'tbls37':('Tables','Mode 0000 nested table machine with computed Set, Get and Jump',wiki('Tables',154811),[
(tables('quiet'),'quiet'),
('{"0":{"Jump":{"Line Number":"finish"}},"1":{"Set":{"Table":"Output","Index":"0","Value":"no"}},"finish":{"Set":{"Table":"Output","Index":"0","Value":"ok"}}}','ok'),
('{"0":{"Set":{"Index":"answer","Value":"42"}},"1":{"Set":{"Table":"Output","Index":"0","*Value":{"Get":{"Table":"Global","Index":"answer"}}}}}','42'),
('{"0":{"Set":{"Table":"Output","Index":"0","*Value":{"Get":{"Table":"Global","Index":"missing"}}}}}','NULL')],'{'),
'frtime37':('frtime','Reactive cells with lifted arithmetic, synchronous updates and sampling','docs.racket-lang.org/frtime/index.html',[
(lang+'(define x (new-cell 1))\n(define y (* 6 x))\n(set-cell! x 7)\n(display (value-now y))','42'),
(lang+'(define a (new-cell "oak"))\n(display (value-now (string-append a "s")))','oaks'),
(lang+'(define a (new-cell 8))\n(define b (- a 4))\n(display (value-now b))\n(set-cell! a 9)\n(display (value-now b))','45')],lang+'(set-cell! 1 2)'),
'fcl37':('FCL','Flow chart language with symbolic data, assignment and control transfer','raspi.itu.dk/people/sestoft/pebook/jonesgomardsestoft-letter.pdf#page=80',[
('read;\nenter:\nx := quote 6;\nreturn * x quote 7;','42'),
('read;\na:\nx := quote 3;\ngoto loop;\nloop:\nx := - x quote 1;\nif > x quote 0 goto loop else done;\ndone:\nreturn x;','0'),
('read;\na:\nx := cons quote a cons quote b quote ();\nreturn hd tl x;','b')],'read;\na:\nreturn hd quote ();'),
'tomoop37':('TOM object-oriented','Class entry, message sends to stdio and counted loops','www.ntecs.de/examples/lang/html/tom.en.html',[
(tomprog('[[stdio out] print 6*7];'),'42'),
(tomprog('for( int i=1; i<=4; ++i ) [[stdio out] print (i*i, " ")];'),'1 4 9 16 '),
(tomprog('[[[stdio out] print "hi"] nl];'),'hi\n')],tomprog('[[stdio out] bogon 3];')),
'poly37':('PolyStack','Type deque, secondary names and type class checks',wiki('PolyStack',127708),[
('Num Int ?<','Some'),('Ord Float ?<','None'),('"arg" POLY LIST','[arg]'),('Int String ROLL DROP','String')],'DUP'),
'squig37':('Squi~~le','String assignments, alphabet lookup, functions and concatenation',wiki('Squi~~le',171615),[
('~4[a~7[8\n~9[a\n~9[9','hi'),('~1[hi\n~3[hey\n~2[hi\n~8[hi','hey'),('~4[a~7[ab\n~4[b~7[cd\n~5[a~6[b\n~3[a','abcd')],'~9[27'),
'righght37':('Righght','Object feature allocation, indexing and display',wiki('Righght',177663),[
('k2~; k[42,Cool]; !k1<','42'),('q2~; q[Cool]; !q2<','1'),('q1~; q[hello]; !q1<','hello'),('!"cat"','cat')],'!p2<')}
labels={k:[n,d+' / CPython WASI'] for k,(n,d,*_) in data.items()}
def register(reg):
 for k,(n,d,ref,t,bad) in data.items():reg(k,'python',['-B','/tools/spr52037a/guest.py',k],t,ref)
