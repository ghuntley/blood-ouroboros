import json
D='__INSERT_TABLE__'
def empty(s):
    escape={ord(c):'"'+c for c in '"∅Ø+-•^·;/M#BITSR`模:\n\t\r '}
    return D.join(x.translate(escape) for x in s.split(D))+':'
def biz(s):
    return ''.join(('output string '+x+'\n' if x else '')+('output char 10\n' if j<len(s.split('\n'))-1 else '') for j,x in enumerate(s.split('\n')))
def trow(s):
    assert s.endswith('\n') and not any(c in s for c in '#<\r')
    return ''.join('- '+v+'\n' for v in s[:-1].split('\n'))
def a345(s):
    assert s.isascii()
    esc={ord(c):'\\x%02x'%ord(c) for c in '#<"\\$`\n\t\r'}
    return 'pt "'+s.translate(esc)+'"\n'
def ucc(s):
    return 'data is '+json.dumps(s,ensure_ascii=False)+'\nwrite data\n'
def finity(s):
    return json.dumps(s,ensure_ascii=False)+' -> OUTPUT\n'
wrap=dict(empty31=empty,bizoffers=biz,trow31=trow,a345tape=a345,ucancode=ucc,finity=finity)
labels={
'empty31':['Empty','Text expressions, subtraction, substitutions and quoting / CPython WASI'],
'bizoffers':['BizOffers','Offers-free register machine and arithmetic / CPython WASI'],
'ucancode':['UCanCode','Sequential 1.1 scalar assignments, write, comparisons / CPython WASI'],
'trow31':['Trow','Sentence list and sample evaluator / CPython WASI'],
'a345tape':['A345120268A9','Single-cell absolute and relative tape subset / CPython WASI'],
'finity':['Finity','16-bit arithmetic and conditional goto subset / CPython WASI']}
tests={
'empty31':[('ab+c:','abc'),('abc-bc:','a'),('"Buy%Milk:','Buyilk'),('H%cllo" World!;e:','Hello World!')],
'bizoffers':[('set 10 out a\noperate a x 7 out z\noutput char z','F'),('set 0 out t\nif t\noutput string no\nifnot t\noutput string yes','yes'),('goto 3\noutput char 66\noutput char 65','A')],
'ucancode':[('a is 7\nb is 6\nc is a times b\nwrite c','42'),('x is "a b"\ny is the length of x\nwrite y','3'),('a is ab\nb is cd\nc is a joined with b\nwrite c','abcd')],
'trow31':[('[dir]\n"north"\n- go <dir>','go north\n'),('[a]\n"arc"\n[b]\n"tar"\n- <a> <b>\n- <b> <a>','arc tar\ntar arc\n'),('# test\n- hello','hello\n')],
'a345tape':[('wt a + 64;wt r + 1;rb;wt r + 2;rb','AC'),('wt a + 9;wt r - 11;rt','-2'),('pt "abc\\n"','abc\n')],
'finity':[('x = 6 * 7\nx -> OUTPUT','42'),('i = 0\n:LOOP\ni -> OUTPUT\ni = i + 1\nGOTO LOOP IF i < 3','012'),('x = 0 - 1\nx -> OUTPUT','65535')]}
negative=dict(empty31='x+y',bizoffers='output char z',ucancode='write unknown',trow31='- <missing>',a345tape='wt r / 9',finity='GOTO BAD')
def register(reg):
 for k in wrap:
  reg(k,'python',['-B','/tools/spire48631a/main.py',k],tests[k],'esolangs.org/wiki/'+labels[k][0])
