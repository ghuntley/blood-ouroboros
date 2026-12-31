import json
from pathlib import Path
def muffin(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1] and '\r' not in s
 return recipe.replace('Hello, world!',s[:-1])
wrap={'muffin':muffin}
recipe='\nMuffin recipe\ningredients\n    "Hello, world!" brand Flour\nmethod\n    1. set up a Muffin Cup\n    2. add Flour into Muffin Cup\n    3. microwave Muffin Cup\n    4. serves 1\n'
fibonacci='\nMuffin recipe\ningredients\n    1 Blueberry\n    19 grams of Butter\nmethod\n    1. set up 4 Bowls\n    2. add Blueberry into 3rd Bowl\n    3. add water to 1st Bowl at a 1:1 ratio\n    4. pour half of contents of 1st Bowl into 4th Bowl\n    5. remove Butter from 4th Bowl\n    6. if 4th Bowl is not empty, proceed to step 15\n    7. place 3rd Bowl in the oven and bake at 190C\n    8. clean 4th Bowl\n    9. pour contents of 2nd Bowl into 4th Bowl\n    10. add water to 3rd Bowl at a 1:1 ratio\n    11. pour half of contents of 3rd Bowl into 2nd Bowl\n    12. pour contents of 4th Bowl into 3rd Bowl\n    13. add Blueberry into 1st Bowl\n    14. go back to step 3\n    15. serves 1\n'
rows=[('muffin', 'Muffin', 'muffin', ('\nMuffin recipe\ningredients\n    "Hello, world!" brand Flour\nmethod\n    1. set up a Muffin Cup\n    2. add Flour into Muffin Cup\n    3. microwave Muffin Cup\n    4. serves 1\n', 'Hello, world!\n'), ('\nMuffin recipe\ningredients\n    1 Blueberry\n    19 grams of Butter\nmethod\n    1. set up 4 Bowls\n    2. add Blueberry into 3rd Bowl\n    3. add water to 1st Bowl at a 1:1 ratio\n    4. pour half of contents of 1st Bowl into 4th Bowl\n    5. remove Butter from 4th Bowl\n    6. if 4th Bowl is not empty, proceed to step 15\n    7. place 3rd Bowl in the oven and bake at 190C\n    8. clean 4th Bowl\n    9. pour contents of 2nd Bowl into 4th Bowl\n    10. add water to 3rd Bowl at a 1:1 ratio\n    11. pour half of contents of 3rd Bowl into 2nd Bowl\n    12. pour contents of 4th Bowl into 3rd Bowl\n    13. add Blueberry into 1st Bowl\n    14. go back to step 3\n    15. serves 1\n', '1\n1\n2\n3\n5\n8\n13\n21\n34\n55\n89\n144\n233\n377\n610\n987\n1597\n2584\n4181\n6765\n'), 'Muffin recipe\ninvalid')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 pins=json.loads((Path(__file__).resolve().parents[1]/'licenses/teamjsei/pins.json').read_text())
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsei-'+n+'.js'],[a,b],pins[pkg].split('://')[1])
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
