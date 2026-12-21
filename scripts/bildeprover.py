#!/usr/bin/env python3
"""Render selected texture evidence from private copies, without modifying assets."""
import json
from pathlib import Path
import UnityPy
from PIL import Image,ImageDraw
root=Path(__file__).resolve().parents[1]/'local'
names={'MagazineTexture_Music','MagazineTexture_DNA','Kitchen_PosterQuest','SecretRoom_Poster','MagazineTexture_Kids_01','ArdwinHouse_Text','MagazineTexture_Tardigrade','MagazineTexture_Maya','NewsPaperTexture','BoxesTextures','Boxes2Textures','PrintedCircuit_Text'}
items=[];seen=set()
for p in sorted((root/'input/StreamingAssets/aa/StandaloneWindows64').glob('*.bundle')):
    if not any(x in p.name for x in ['hall_scenes','livingroom_scenes','kitchen_scenes','bedroom_scenes','attic_scenes','duplicate_textures']): continue
    e=UnityPy.load(str(p))
    for o in e.objects:
        if o.type.name!='Texture2D':continue
        t=o.read()
        if t.m_Name not in names or t.m_Name in seen:continue
        seen.add(t.m_Name);im=t.image.convert('RGB');im.thumbnail((390,330));items.append((t.m_Name,im))
canvas=Image.new('RGB',(1200,380*((len(items)+2)//3)), '#dddddd');draw=ImageDraw.Draw(canvas)
for i,(name,im) in enumerate(items):
    x=(i%3)*400;y=(i//3)*380;canvas.paste(im,(x,y+30));draw.text((x+5,y+5),name,fill='black')
canvas.save(root/'image-contact-sheet.jpg');print(len(items),'textures rendered')
