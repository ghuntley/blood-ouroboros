"""Replay only the two approved historical registrations with the local interpreter paths."""
import atlas49a,atlas38c
from sun56061a import checks
labels={}
wrap={}
def register(reg):
 def prior(name,vm,args,tests,ref):
  if name in checks:
   reg(name,vm,['-B','/tools/sun56061a/'+name+'.py',*args[2:]],[*tests,checks[name]],ref)
 atlas49a.register(prior)
 atlas38c.register(prior)
