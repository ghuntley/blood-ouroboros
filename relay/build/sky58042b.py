import json
def synd(s):
 return '#lang syndicate\n(spawn* (printf "~a" (string-append '+json.dumps(s[:1],ensure_ascii=False)+' '+json.dumps(s[1:],ensure_ascii=False)+')))\n'
labels={'syndsky42':['syndicate','Syndicate/rkt actor setup, messaging and string expressions / CPython WASI']}
wrap={'syndsky42':synd}
controls=[('#lang syndicate\n(spawn* (printf "~a!" (+ 27 15)))','42!'),('#lang syndicate\n(spawn (on-start (printf "~a" (string-append "a" "b"))))','ab'),('#lang syndicate\n(message-struct note (text)) (spawn (stop-when (message (note $s)) (printf "read ~a" s))) (spawn* (send! (note "hi")))','read hi'),(synd('hey!'),'hey!')]
def syndreg(reg):
 reg('syndsky42','python',['-B','/tools/sky58042b.py'],controls,'syndicate-lang.org/tonyg-dissertation/html/')
def actor(s):
 import re
 assert s.isascii()
 parts=[]
 for m in re.finditer(r'[^"\n\r\t]+|.',s,re.S):
    t=m[0]
    if t=='\n':parts.append('eol(TW);')
    elif t in ('"','\r','\t'):parts.append('printChar(TW,asChar('+str(ord(t))+'));')
    else:parts.append('printString(TW,"'+t+'");')
 return '\n'.join(parts)+'\n'
wrap['actorsky42']=actor
labels['actorsky42']=['Actor','Whitewater Actor 1.0 messages and TextWindow output / CPython WASI']
tests=[('printString(TW, asUpperCase("ab" + "cd"));','ABCD'),('printChar(TW,asChar(60+5)); eol(TW);','A\n'),('printString(TW,asString(asChar(90))+"0");','Z0'),(actor('hello "x"\n'),'hello "x"\n')]
def register(reg):
 syndreg(reg)
 reg("saysky42","python",["-B","/tools/sky58042d.py"],cases,"esolangs.org/w/index.php?title=Sayonara&oldid=78442")
 reg('actorsky42','python',['-B','/tools/sky58042c.py'],tests,'archive.org/details/bitsavers_theWhitewa7Actor1.0Manual1987_39443607')
class Term(str):pass
D='__INSERT_TABLE__'
codec={i:' ('+{' ':'space','\n':'newline','\t':'tab','\r':'return','(':'leftParen',')':'rightParen'}.get(chr(i),chr(i))+')' for i in [9,10,13,*range(32,127)]}
def say(s):
 assert set(map(ord,s))<=codec.keys()
 term=Term('(main x (output'+D.join(t.translate(codec) for t in s.split(D))+')) (1)\n')
 term.text=s
 return term
def quote(x):return json.dumps(x).translate({ord(c):r'\u%04x'%ord(c) for c in '@QUYZ~{}?$&'})
def compress(s):
 import string,collections
 chunks=s.split(D);rules=[]
 for token in list('kqvKMO')+['W'+n for n in string.digits+string.ascii_lowercase]:
    if len(rules)==24:break
    if token in s or any(token in chunk for chunk in chunks) or token in '0123456789abcdefX@"\\^[]':continue
    candidates={}
    for n in (8,21,36):
        cnt=collections.Counter(t[i:i+n] for t in chunks for i in range(0,len(t)-n+1,n))
        for word,_ in cnt.most_common(8):
            candidates[word]=sum(t.count(word) for t in chunks)*(n-1)
    if not candidates:break
    word=max(candidates,key=candidates.get)
    if candidates[word]<180:break
    trial=[t.replace(word,token) for t in chunks]
    if any(t.endswith("W") for t in trial[:-1]) or [t.replace(token,word) for t in trial]!=chunks:continue
    rules.append((token,word))
    chunks=trial
 text=quote(D.join(chunks))
 for k,v in reversed(rules):text='(string-replace '+text+' '+quote(k)+' '+quote(v)+')'
 return text
def send_struct(t):
 if not isinstance(t,Term):return synd(t)
 v=' '.join('"' + ''.join(r'\u%04x'%ord(c) for c in codec.get(i,'')) + '"' for i in range(128))
 return '#lang syndicate\n(require racket/string)\n(spawn* (printf "(main x (output") (for ((c (in-string '+compress(t.text)+'))) (printf "~a" (vector-ref (vector '+v+') (char->integer c)))) (printf ")) (1)\\n"))\n'
wrap.update(syndsky42=send_struct,saysky42=say)
labels['saysky42']=['Sayonara','First-order Boolean relations with constructor matching and character structures / CPython WASI']
cases=[('(main x (output (a) (b))) (1)','ab'),('(main x (output (a))) (0) (main x (output (B))) (ok (B)) (ok (B)) (1)','B'),('(main x (output (1) (space) (0))) (= x x) (= y y) (1)','1 0'),(say('A()\n'),'A()\n')]
controls.append((send_struct(say('ok')),str(say('ok'))))
controls.append(('#lang syndicate\n(require racket/string)\n(spawn* (printf "~a" (string-replace "aba" "a" "x")))','xbx'))
