import uharfbuzz as hb,sys,json
face=hb.Face(hb.Blob.from_file_path('../fonts/allo/MiseSans-Regular.ttf'));font=hb.Font(face);U=face.upem
def shape(s,feat=True):
    b=hb.Buffer();b.add_str(s);b.guess_segment_properties()
    hb.shape(font,b,{'ss01':feat,'ss02':feat,'calt':feat});r=[];x=0
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        r.append((font.glyph_to_string(i.codepoint),i.cluster,x+p.x_offset,p.x_advance));x+=p.x_advance
    return r,x
if __name__=='__main__':
    for s in sys.argv[1:]:
        r,x=shape(s);print(s,round(x/U,2),' '.join(g for g,*_ in r))
