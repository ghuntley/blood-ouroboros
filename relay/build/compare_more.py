"""From the 512-stage development tree use PYTHONPATH=build python3 compare_more.py >additional.csv"""
import crosscheck as c
import itertools
languages='spel symel elo vega survey aster'.split()
pairs=list(itertools.combinations(languages,2))+[('crab','krab'),('js','tinyjs'),('js','tel'),('js','wang'),('js','jist'),('js','lipi'),('kavun','tengo'),('lil','tcl'),('bpp','sh'),('dao','go'),('azula','c'),('colon','python')]
import tempfile,subprocess
from pathlib import Path
from test import R
def check(job):
 author,peer,i=job
 if "c" not in (author,peer):return c.check(job)
 src,out=c.G[author]["tests"][i]
 def execute(k):
  if k!="c":return subprocess.run(c.command(k),input=src.encode(),capture_output=True,timeout=30)
  with tempfile.TemporaryDirectory() as d:
   (Path(d)/"input").write_bytes(src.encode())
   return subprocess.run(["sh","drivers/cc.sh",k,str(R),d],input=b"",capture_output=True,timeout=30)
 control=execute(author)
 if control.returncode or control.stdout!=out.encode():raise ValueError(job)
 cross=execute(peer)
 result="nonzero exit" if cross.returncode else "equal output" if cross.stdout==control.stdout else "different output"
 return [author,peer,i+1,src,repr(out.encode()),result,cross.returncode,repr(cross.stdout[:80]),c.hashlib.sha256(cross.stdout).hexdigest()]

if __name__=='__main__':
 out=c.csv.writer(c.sys.stdout)
 out.writerow('source_language tested_on example program expected result exit_code output_preview output_sha256'.split())
 jobs=[(a,b,i) for x,y in pairs for a,b in [(x,y),(y,x)] for i in range(2)]
 with c.ThreadPoolExecutor(5) as pool:out.writerows(pool.map(check,jobs))
