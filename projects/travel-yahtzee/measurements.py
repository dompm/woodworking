"""Refresh the guide's inch measurements from live OpenSCAD manifests."""
from fractions import Fraction
import json
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent

def read_manifest(joinery='butt', track='groove', definitions=()):
    with tempfile.TemporaryDirectory() as tmp:
        output=Path(tmp)/'manifest.echo'
        command=['openscad','-o',str(output),'-D','mode="manifest"',
                 '-D',f'joinery="{joinery}"','-D',f'track="{track}"']
        for definition in definitions:command+=['-D',definition]
        result=subprocess.run(command+[str(HERE/'yahtzee_box.scad')],capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stderr)
        lines=output.read_text()
        if 'ERROR:' in lines or 'WARNING:' in lines:raise RuntimeError(lines)
        rows=[json.loads(line[6:]) for line in lines.splitlines() if line.startswith('ECHO: ')]
        assert rows[0][0]=='dimensions'
        return rows[0][1:],{row[1]:dict(position=row[2],size=row[3]) for row in rows[1:]}

def fraction(value):
    f=Fraction(round(value*16),16)
    whole,remainder=divmod(f.numerator,f.denominator)
    return (f'{whole} ' if whole and remainder else str(whole) if whole else '')+(f'{remainder}/{f.denominator}' if remainder else '')

def inches(value):
    # Fitted dimensions stay decimal instead of being rounded to a saw setting.
    on_grid=abs(value*16-round(value*16))<0.0001
    return f'{fraction(value)} in' if on_grid else f'{value:.4f} in'
def size(values):return ' × '.join(fraction(v) for v in values)+' in'
def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','|'+'---|'*len(headers),
                      *['| '+' | '.join(map(str,row))+' |' for row in rows]])

def sections(definitions=()):
    dim,p=read_manifest(definitions=definitions)
    strip,_=read_manifest(track='strips',definitions=definitions)
    _,finger=read_manifest(joinery='finger',definitions=definitions)
    w,l,h,pad_w,pad_l,front_h,depth,slot=dim
    wall=p['left']['size'][0];base=p['base']['size'][2];lid=p['lid']
    clear=(slot-lid['size'][2])/2
    result={}
    result['overview']=table(['Measurement','Grooved version','Added-strip alternative'],[
        ['Outside width × length × height',size((w,l,h)),size(strip[:3])],
        ['Paper pocket, clear width × length',size((pad_w,pad_l)),size(strip[3:5])],
        ['Wall and bottom stock',size((wall,base)),'Same stock'],
        ['Lid stock',inches(lid['size'][2]),'Same stock'],
    ])
    rows=[]
    for label,name,qty,axes in [('Bottom','base',1,(1,0,2)),('Long sides','left',2,(1,2,0)),
            ('Front','front',1,(0,2,1)),('Back','back',1,(0,2,1)),
            ('Internal dividers','dice_divider',2,(0,2,1)),('Pencil-riser layers','pencil_riser_bottom',2,(0,1,2)),
            ('Sliding lid','lid',1,(1,0,2))]:
        values=[p[name]['size'][axis] for axis in axes]
        if name=='lid':
            values=[values[0]+clear,values[1]+2*clear,values[2]]
            label='Lid blank — trim to fit'
        rows.append([label,qty,size(values)])
    result['cutlist']='#### Butt joints with routed grooves: blank sizes\n\n'+table(
        ['Part','Qty','Length × height/width × thickness'],rows)
    result['cutlist']+='\n\nThe crosspiece widths assume actual '+inches(wall)+' walls. If your plywood is thinner, use the dry-fitted inside width as the gauge for the front, back and dividers.'
    result['cutlist']+='\n\nFor finger joints, the front and back are '+inches(finger['front']['size'][0])+' wide instead; use the finger-joint cut list for those corners.'
    groove_stop=p['back']['position'][1]
    result['grooves']=table(['Setting','Inches','Reference'],[
        ['Groove lower edge',inches(front_h),'Up from each side wall’s bottom edge'],
        ['Groove depth',inches(depth),'Into the inside face, not through the wall'],
        ['Model groove width',inches(slot),'Fit to the actual finished lid'],
        ['Model thickness clearance, total',inches(2*clear),'Above and below the lid combined'],
        ['Upper lip',inches(p['left']['size'][2]-front_h-slot),'From groove’s upper edge to wall’s top'],
        ['Wood behind groove',inches(wall-depth),'Remaining wall thickness'],
        ['Rear end of groove',inches(groove_stop),'From front end of long wall'],
        ['Uncut rear length',inches(l-groove_stop),'Rear joint area'],
    ])
    front_inside=p['front']['position'][1]+wall
    pencil=p['pencil_divider'];dice=p['dice_divider'];riser=p['pencil_riser_bottom']
    rows=[['Paper bay',inches(pencil['position'][1]-front_inside),'Clear space'],
          ['Paper-side divider, near face',inches(pencil['position'][1]-front_inside),'Position from front inside face'],
          ['Pencil bay',inches(riser['size'][1]),'Clear space between dividers'],
          ['Dice-side divider, near face',inches(dice['position'][1]-front_inside),'Position from front inside face'],
          ['Dice bay',inches(p['back']['position'][1]-dice['position'][1]-wall),'Clear space'],
          ['Each divider height',inches(dice['size'][2]),'Above the top of the applied bottom'],
          ['Pencil floor height',inches(riser['size'][2]+p['pencil_riser_top']['size'][2]),'Two layers above the box floor']]
    result['layout']=table(['Measurement','Inches','Meaning'],rows)
    result['lid']=table(['Lid-fit check','Inches','How to use it'],[
        ['Lid blank, length × width × thickness',size((lid['size'][1]+clear,lid['size'][0]+2*clear,lid['size'][2])),'Trim edges until it slides freely; blank is not final fit'],
        ['Model fitted lid length',inches(lid['size'][1]),'Reference only; fit to your assembled box'],
        ['Model fitted lid width',inches(lid['size'][0]),'Reference only; fit to your grooves'],
        ['Model side clearance, each edge',inches(clear),'Between lid edge and groove bottom'],
        ['Lid engagement in each groove',inches(depth-clear),'Overlap supporting the lid'],
        ['Lid underside above box floor',inches(lid['position'][2]-base),'Check over pencil and dice'],
        ['Pin centre from either side',inches(w/2),'Centre of front wall'],
        ['Pin centre back from front outside face',inches(wall/2),'Centre of front wall thickness'],
    ])
    return result

def update_readme():
    path=HERE/'README.md';text=path.read_text()
    for name,content in sections().items():
        start=f'<!-- measurements:{name} -->';end=f'<!-- /measurements:{name} -->'
        pattern=re.escape(start)+r'.*?'+re.escape(end)
        text,count=re.subn(pattern,lambda _:start+'\n'+content+'\n'+end,text,flags=re.S)
        assert count==1,f'Missing or duplicate measurement block: {name}'
    path.write_text(text)

if __name__=='__main__':update_readme()
