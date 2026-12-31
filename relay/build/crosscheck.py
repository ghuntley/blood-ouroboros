"""Test candidate overlap on the exact Wasmer dispatch. Cross-tests inform human review."""
import csv,sys,subprocess,hashlib
from concurrent.futures import ThreadPoolExecutor
from test import G,command
pairs=[('ez','ezlang'),('qlang','qgo'),('ludwig','ludwig_ldg'),('monkey','grol'),('monkey','lizard'),('monkey','alipp'),('js','ts'),('js','movejs'),('lua','teal'),('bqn','apl'),('fennel','lissp'),('k','bqn'),('grol','lizard'),('rhai','rust'),('lua','moon'),('coco','coffee'),('live','coffee'),('live','coco'),('starlark','python')]
def check(job):
 author,peer,i=job
 src,out=G[author]['tests'][i]
 def execute(k):
  return subprocess.run(command(k),input=src.encode(),capture_output=True,timeout=15)
 control=execute(author)
 if control.returncode or control.stdout!=out.encode():raise ValueError(('own program failed',author,i))
 base=[author,peer,i+1,src,repr(out.encode())]
 try:
  cross=execute(peer)
  label='nonzero exit' if cross.returncode else 'equal output' if cross.stdout==control.stdout else 'different output'
  return base+[label,cross.returncode,repr(cross.stdout[:80]),hashlib.sha256(cross.stdout).hexdigest()]
 except subprocess.TimeoutExpired:return base+['timeout','','','']
if __name__=='__main__':
 out=csv.writer(sys.stdout)
 out.writerow('source_language tested_on example program expected result exit_code output_preview output_sha256'.split())
 jobs=[(a,b,i) for x,y in pairs for a,b in [(x,y),(y,x)] for i in range(2)]
 with ThreadPoolExecutor(5) as pool:out.writerows(pool.map(check,jobs))
