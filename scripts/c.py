import pymupdf,sys,os
src,f,out,x0,y0,x1,y1,dpi=sys.argv[1:9]
p=pymupdf.open(os.path.join(src,f))[0]; r=p.rect
clip=pymupdf.Rect(r.width*float(x0),r.height*float(y0),r.width*float(x1),r.height*float(y1))
p.get_pixmap(dpi=int(dpi),clip=clip).save(out)
