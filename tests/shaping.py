"""Set a line of text in the font and read back which letters turned bold and which pictures were drawn."""
import re
import uharfbuzz as hb

PIC = re.compile(r'clock\d+|hours\d+|night|cal\d+|oven\d?|thermo\d?|flame\d|broil|dial\d|(?:cup|tbsp|tsp|pint|quart|gal|stick)\d+|beaker|scale|can|jar|packet|grain\d|drop\d')

def init(font):
    global f, ORDER
    f = hb.Font(hb.Face(hb.Blob.from_file_path(font))); ORDER = open(font + '.names').read().split('\n')

def look(t):
    """-> [1 for each bold letter], [(position, picture)]"""
    b = hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(f, b, {'calt': 1, 'ss01': 1, 'ss02': 1})
    bold, pics = [0] * len(t), []
    for g in b.glyph_infos:
        n = ORDER[g.codepoint]
        if PIC.fullmatch(n): pics.append((g.cluster, n))
        elif re.search(r'\.[bthofmi]$', n): bold[g.cluster] = 1
    return bold, pics
