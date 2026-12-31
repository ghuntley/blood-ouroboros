def clip(s):
 return '"'+s.replace('.','.u002e.u002e').replace('"','."').replace('\n','.u000a').replace('\r','.u000d')+'"'
wrap={'clip':clip}
labels={'clip':['Clip','Local Scheme / BiwaScheme']}
def register(reg):
 reg('clip','qjs',['--std','--script','/tools/schemetwentytwo/clip.js'],[
 ('*8F2[Fx+3x','40'),('+2[d*3d]5','17'),('+QW[Q*3 4','14'),
 ('+ "abc" *3 "x"','abcxxx'),('"abc de.".. .U..U.=..="','abc de". .u.U.-.=')],
 'esolangs.org/wiki/Clip')
