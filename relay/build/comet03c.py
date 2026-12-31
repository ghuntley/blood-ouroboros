def teiwaz(s):
    assert s.endswith('\n')
    return '#next.twz\nwrite('+ascii(s[:-1])+')\n'
labels={'teiwaz':['Teiwaz','Independent Teiwaz expression and iteration interpreter / CPython WASI']}
wrap={'teiwaz':teiwaz}
def register(reg):
    reg('teiwaz','python',['-B','/tools/comet03c/teiwaz.py'],[
     ('k <- [x^2 for x in interval(1,4)]\nwrite(k[-1]+k[0])','17\n'),
     ('users <- ["EUROPA","aSia"]\nfor u in users:\n    write(f"Hello {u.title()}!")','Hello Europa!\nHello Asia!\n'),
     ('a <- array(interval(1,10))\nwrite(min(a)+max(a))','11\n'),
     ('a <- [9,2]\na.append(6)\nwrite(sorted(a),a.length(),sep <- "/",end <- "")','[2, 6, 9]/3'),
     (teiwaz('A^B <- 😀\n"D"\n'),'A^B <- 😀\n"D"\n')],'esolangs.org/w/index.php?title=Teiwaz&oldid=184297')
