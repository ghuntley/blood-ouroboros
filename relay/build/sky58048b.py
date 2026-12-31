import json
D='__INSERT_TABLE__'
class Where(str):pass
cmd='where is my v%d?\nwait. is my mobile here?\n'
declare="I've forgot where I put my %s for the %dth time!\n"
header=''.join(declare%('v'+str(j),j) for j in range(1,128))
def enc(s):return s.translate({ord(c):cmd%ord(c) for c in set(s)})
def emit(s):
 assert s.isascii() and chr(0) not in s
 t=Where(header+D.join(map(enc,s.split(D))))
 t.raw=s;return t
def prog(s):return '#include "generics.h"\nint main(int argc, char *argv[]) { InitDynace(&argc); '+s+' return 0; }\n'
def producer(t):
 return prog('object text = gNewWithStr(String, '+json.dumps(t.raw)+'); for (int j=1; j<128; ++j) printf('+json.dumps(declare.replace("%s","v%d"))+',j,j); for (int i=0; i<gLength(text); ++i) printf('+json.dumps(cmd)+', gStringValue(text)[i]); gDispose(text);')
wrap={'where48':emit,'dynace48':producer}
labels={'where48':['Where is my esolang?','Wait register and named storage, arithmetic, mobile output / C WASI'],'dynace48':['Dynace','Object-oriented C generic dispatch, String and ShortInteger / CPython WASI']}
out='wait. is my mobile here?\n'
wt=[(declare%('cost',5)+declare%('item',70)+'wait. what about my cost?\n'+out,'A'),(declare%('bell',66)+'wait. is my spare here?\n'+declare%('other',9)+'where is my spare?\n'+out,'B'),("I've forgot where I put my h for the 72nd time!\n"+out+"I've forgot where I put my i for the 105th time!\n"+out,'Hi')]
dt=[(prog('object s = gNewWithStr(String, "hi"); gChangeStrValue(s, "dog"); printf("%d", (int)gLength(s)); gDispose(s);'),'3'),(prog('object n = gNewWithInt(ShortInteger, 2); gChangeShortValue(n, gShortValue(n)*7); printf("%d", gShortValue(n)); gDispose(n);'),'14'),(prog('object words = gNewWithStr(String, "abc"); for (int k=0; k<gLength(words); ++k) printf("(%d)", gStringValue(words)[k]); gDispose(words);'),'(97)(98)(99)')]
negative={'dynace48':prog('object n = gNewWithInt(ShortInteger, 2); printf("%s", gStringValue(n));'),'where48':'where is my missing?\n'+out}
def register(reg):
 reg('dynace48','python',['-B','/tools/dynace58048.py'],dt,'github.com/blakemcbride/Dynace/tree/c225db977b16bdc09f9872133e099d3674a8660d')
 reg('where48','sky58048b',['where48'],wt,'esolangs.org/w/index.php?title=Where_is_my_esolang%3F&oldid=177324')
