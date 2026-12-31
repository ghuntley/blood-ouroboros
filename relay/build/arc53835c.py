"""Existing profiles with additional string operations. No new language IDs."""
wrap={}
labels={}
def register(reg):
 import tinyfiveb,tinysix
 def change(k,vm,args,tests,ref):
  if k in ('swift','vimscript'):
   reg(k,vm,['-B','/tools/arc53835a/'+k+'.py'],tests,ref)
 tinyfiveb.register(change)
 tinysix.register(change)
