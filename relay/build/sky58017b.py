from sky58017a import lyth
labels={'lyth17':['Lythnology','Word properties, conditionals, transformations / CPython WASI']}
wrap={'lyth17':lyth}
controls=[('DOG IS BLUE SAY DOG','BLUE'),('PRINT IS SAY CAT IS CA WITH T PRINT CAT PAUSE SAY SUN','CAT\nSUN'),('NEXT TRANSFORMS ONE TO TWO TO THREE COUNT IS ONE NEXT COUNT IF COUNT IS TWO SAY YES THEN','YES')]
bad=['SAY','DOG IS']
def register(reg):reg('lyth17','python',['-B','/tools/sky58017b/main.py'],controls,'esolangs.org/w/index.php?title=Lythnology&oldid=157113')
