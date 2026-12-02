"""Reproducible palette simulation; not a clinical accessibility certification."""
from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageOps, ImageDraw
from colorspacious import cspace_convert
from matplotlib import colormaps


def check(root):
    colors=colormaps['cividis'](np.linspace(0,1,256))[:,:3]
    weights=np.array([.2126,.7152,.0722])
    def luminance(rgb):
        linear=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
        return linear @ weights
    results={}
    for cvd in ['protanomaly','deuteranomaly','tritanomaly']:
        simulated=np.clip(cspace_convert(colors,{'name':'sRGB1+CVD','cvd_type':cvd,'severity':100},'sRGB1'),0,1)
        lum=luminance(simulated)
        results[cvd]={'severity':100,'endpoint_luminance':[float(lum[0]),float(lum[-1])],
                      'fraction_adjacent_luminance_non_decreasing':float(np.mean(np.diff(lum)>=-1e-5))}
    results['method']='colorspacious Machado et al. simulation, severity 100; clipping into sRGB; inspect actual charts too.'
    results['limitations']='Simulation is not a guarantee for all viewers. Labels, point position, line/marker shape, and table provide alternatives to color.'
    out=root/'reports'
    (out/'accessibility_check.json').write_text(json.dumps(results,indent=2)+'\n')
    sheets=[]
    for variant in ['normal','deuteranomaly']:
        sheet=Image.new('RGB',(1200,1010),'white');draw=ImageDraw.Draw(sheet)
        draw.text((10,5),f'All six charts: {variant}'+(' (severity 100 simulation)' if variant!='normal' else ''),fill='black')
        for i,path in enumerate(sorted((out/'figures').glob('0*.png'))):
            img=Image.open(path).convert('RGB')
            if variant!='normal':
                rgb=np.asarray(img)/255
                rgb=np.clip(cspace_convert(rgb,{'name':'sRGB1+CVD','cvd_type':variant,'severity':100},'sRGB1'),0,1)
                img=Image.fromarray((rgb*255).astype('uint8'))
            img=ImageOps.contain(img,(590,310))
            sheet.paste(img,(5+(i%2)*600,35+(i//2)*325))
        name=f'chart_review_{variant}.png';sheet.save(out/name);sheets.append(name)
    return results

if __name__=='__main__':
    print(json.dumps(check(Path(__file__).resolve().parents[1]),indent=2))
