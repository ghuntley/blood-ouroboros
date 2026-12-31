def infinity(s):
    if s.endswith('\n') and not any(c in s[:-1] for c in '\n\r\\'):
        quoted=(' + '+repr('"')+' + ').join('"'+v+'"' for v in s[:-1].split('"'))
        if "'" not in s:quoted=repr(s[:-1])
        return 'print('+quoted+')\n'
    return 'print('+ascii(s)+', end <- "")\n'
labels={'absoluteinfinity':['Absolute Infinity','Independent Absolute Infinity Beta subset / CPython WASI']}
wrap={'absoluteinfinity':infinity}
def register(reg):
    reg('absoluteinfinity','python',['-B','/tools/nova03c/infinity.py'],[
      ('a <- 84 @ 126\nprint(a, 2^5, sep <- ":")','42:32\n'),
      ('word <- "abcd"\nprint(-word,word*1.5)','dcba abcdab\n'),
      ('print("ababa"*"aba")','[0, 2]\n'),
      ('v <- [3,7,9]\nprint(v[1.9],v-[3,9])','7 [7]\n'),
      ('print(-True,7>>1) # ignore','False 3.5\n'),
      (infinity('"<- x^y\n\'z'),'"<- x^y\n\'z')],'esolangs.org/w/index.php?title=Absolute_Infinity&oldid=189057')
