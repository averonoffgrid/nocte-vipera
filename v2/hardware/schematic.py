#!/usr/bin/env python3
"""Build a native, editable KiCad schematic from the same connectivity as PCB."""
import re, json, math, uuid
from pathlib import Path
from design import parts, H, rootid, ident
S=Path('/usr/share/kicad/symbols')
def q(s):return json.dumps(str(s),ensure_ascii=False)
def uid():return str(uuid.uuid4())
def body_extract(text,start):
 depth=0;quoted=False;escaped=False
 for i in range(start,len(text)):
  a=text[i]
  if quoted:
   if escaped:escaped=False
   elif a=='\\':escaped=True
   elif a=='"':quoted=False
  elif a=='"':quoted=True
  elif a=='(':depth+=1
  elif a==')':
   depth-=1
   if depth==0:return text[start:i+1]
 raise ValueError('unterminated')
def libsym(lib,name):
 text=(S/(lib+'.kicad_sym')).read_text()
 m=re.search(r'\n\t\(symbol "'+re.escape(name)+r'"\s',text)
 s=body_extract(text,m.start()+2)
 return s.replace('(symbol "'+name+'"','(symbol "'+lib+':'+name+'"',1)
def props(ref,val,fp):
 return f'(property "Reference" {q(ref)} (at 0 7.62 0) (effects (font (size 1.27 1.27)))) (property "Value" {q(val)} (at 0 -7.62 0) (effects (font (size 1.27 1.27)))) (property "Footprint" {q(fp)} (at 0 0 0) (effects (font (size 1.27 1.27)) (hide yes)))'
def sympin(n,name,x,y,ang,typ='passive'):
 return f'(pin {typ} line (at {x} {y} {ang}) (length 2.54) (name {q(name)} (effects (font (size 1.27 1.27)))) (number {q(n)} (effects (font (size 1.0 1.0)))))'
def custom(name,ref,fp,pins):
 return f'''(symbol "{name}" (pin_names (offset 0.9)) (exclude_from_sim no) (in_bom yes) (on_board yes)
 {props(ref,name,fp)}
 (symbol "{name}_0_1" (rectangle (start -10.16 5.08) (end 10.16 -5.08) (stroke (width 0.254) (type default)) (fill (type background))))
 (symbol "{name}_1_1" {''.join(sympin(*a) for a in pins)}))'''
customs={'MLX90640_BAA':custom('MLX90640_BAA','U','Vipera:MLX90640_BAA_TO39',[(1,'SDA',-12.7,2.54,0,'bidirectional'),(4,'SCL',-12.7,-2.54,0,'input'),(2,'VDD',12.7,2.54,180,'power_in'),(3,'GND',12.7,-2.54,180,'power_in')]),
'R78K':custom('R78K','U','Vipera:RECOM_R78K_SIP3',[(1,'VIN',-12.7,2.54,0,'power_in'),(2,'GND',0,-7.62,90,'power_in'),(3,'3V3',12.7,2.54,180,'power_out')])}
(H/'Vipera.kicad_sym').write_text('(kicad_symbol_lib (version 20250114) (generator "kicad_symbol_editor")\n'+'\n'.join(customs.values())+'\n)')
(H/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Vipera")(type "KiCad")(uri "${KIPRJMOD}/Vipera.kicad_sym")(options "")(descr "")))\n')
def customlib(n):
 return customs[n].replace(f'(symbol "{n}"',f'(symbol "Vipera:{n}"',1)
lib={}
for a,b in [('RF_Module','ESP32-S3-MINI-1'),('Device','R'),('Device','C'),('Device','C_Polarized'),('Device','D_Schottky'),('Device','Fuse'),('Device','FerriteBead'),('Connector','TestPoint'),('Connector_Generic','Conn_01x02'),('Mechanical','MountingHole'),('power','PWR_FLAG')]:
 lib[a+':'+b]=libsym(a,b)
for n in customs:lib['Vipera:'+n]=customlib(n)
def pininfo(sym):
 result=[]
 for m in re.finditer(r'\(pin (\w+) (\w+)\s',sym):
  s=body_extract(sym,m.start())
  a=re.search(r'\(at (-?[\d.]+) (-?[\d.]+) (-?[\d.]+)\)',s)
  number=re.search(r'\(number "([^"]+)"',s)
  if a and number:result.append((number[1],*[float(v) for v in a.groups()]))
 return result
# map references to real symbol and A3 canvas position (all coordinates on 1.27 mm grid)
def grid(x): return round(round(x/1.27)*1.27,4)
def pt(x,y):return grid(x),grid(y)
# MCU; power block (upper-right), IR network (mid-right), service (bottom)
where={
 'U1':('RF_Module:ESP32-S3-MINI-1',pt(70,92),0),
 'U2':('Vipera:MLX90640_BAA',pt(248,123),0),
 'U3':('Vipera:R78K',pt(258,49),0),
 'J1':('Connector_Generic:Conn_01x02',pt(160,49),0),
 'F1':('Device:Fuse',pt(187,42),90),
 'D1':('Device:D_Schottky',pt(216,55),180),
 'C1':('Device:C_Polarized',pt(221,71),0),
 'C2':('Device:C',pt(307,51),0),
 'C3':('Device:C',pt(340,51),0),
 'R1':('Device:R',pt(120,58),0),
 'R2':('Device:R',pt(120,86),0),
 'C4':('Device:C',pt(120,112),0),
 'R3':('Device:R',pt(187,121),0),
 'R4':('Device:R',pt(212,121),0),
 'FB1':('Device:FerriteBead',pt(176,106),90),
 'C5':('Device:C',pt(299,121),0),
 'C6':('Device:C',pt(332,121),0),
 'C7':('Device:C',pt(373,51),0),
 'H1':('Mechanical:MountingHole',pt(320,204),0),
 'H2':('Mechanical:MountingHole',pt(355,204),0),
}
for i in range(1,7):where['TP'+str(i)]=('Connector:TestPoint',pt(51+(i-1)*32,199),0)
elements=[]
def fmt(x):return f'{float(x):.4f}'.rstrip('0').rstrip('.') or '0'
def pos(x,y):return f'{fmt(x)} {fmt(y)}'
def wire(a,b):
 if a==b:return
 elements.append(f'(wire (pts (xy {pos(*a)}) (xy {pos(*b)})) (stroke (width 0) (type default)) (uuid "{uid()}"))')
def label(net,xy,rot=0):
 elements.append(f'(label {q(net)} (at {pos(*xy)} {rot}) (effects (font (size 1.05 1.05)) (justify left bottom)) (uuid "{uid()}"))')
def text(s,x,y,size=1.5,bold=False):
 elements.append(f'(text {q(s)} (at {pos(x,y)} 0) (effects (font (size {size} {size}) {"(bold yes)" if bold else ""}) (justify left top)) (uuid "{uid()}"))')
def instance(ref,val,fid,netmap,onboard=True,bom=True,symbol=None,xy=None,rot=None):
 lid,(x,y),a=where[ref] if symbol is None else (symbol,xy,rot)
 a=a or 0
 s=lib[lid]
 # display labels positioned around available symbol shapes
 if ref=='U1':rp=(x-10,y-34);vp=(x+5,y-34)
 elif ref=='U2':rp=(x-8,y-9);vp=(x+13,y-8)
 elif ref=='U3':rp=(x-8,y-9);vp=(x+9,y-9)
 elif ref.startswith('TP'):rp=(x+4,y-4);vp=(x+6,y-1)
 elif ref.startswith('#FLG'):rp=(x,y);vp=(x,y-4)
 elif ref.startswith('H'):rp=(x+4,y-3);vp=(x+4,y)
 else:rp=(x+5,y-2.54);vp=(x+5,y+0.0)
 if ref in ('F1','D1','FB1'):rp=(x-2,y-8.89);vp=(x-2,y-6.35)
 def prop(k,v,at,hide=False):
  return f'(property {q(k)} {q(v)} (at {pos(*at)} {90 if a%180 else 0}) (effects (font (size 1.15 1.15)) (justify left) {"(hide yes)" if hide else ""}))'
 pins=pininfo(s)
 sym=f'(symbol (lib_id {q(lid)}) (at {pos(x,y)} {a}) (unit 1) (exclude_from_sim no) (in_bom {"yes" if bom else "no"}) (on_board {"yes" if onboard else "no"}) (dnp no) (uuid "{ident(ref)}")'
 sym+=prop('Reference',ref,rp,ref.startswith('#'))+prop('Value',val,vp)+prop('Footprint',fid,(x,y),True)
 sym+=''.join(f'(pin {q(n)} (uuid "{uid()}"))' for n,*_ in pins)
 sym+=f'(instances (project "Vipera" (path "/{rootid}" (reference {q(ref)}) (unit 1)))))'
 elements.append(sym)
 seen=set()
 for n,px,py,pa in pins:
  # lib Cartesian Y axis points up, symbol rotation CCW
  ca,sa=math.cos(math.radians(a)),math.sin(math.radians(a))
  tx,ty=round(x+px*ca-py*sa,4),round(y-(px*sa+py*ca),4)
  angle=(pa+a)%360; net=netmap.get(n)
  if net and net.startswith('unconnected-'):net=None
  if (tx,ty,net) in seen:continue
  seen.add((tx,ty,net))
  if not net:
   elements.append(f'(no_connect (at {pos(tx,ty)}) (uuid "{uid()}"))');continue
  # short horizontal/vertical labelled wire. Do not put labels over symbols.
  length=7.62 if ref in ('U1','U2','U3') else 5.08
  if ref=='U1' and angle in (0,180):length=12.7
  dx,dy=-round(math.cos(math.radians(angle)),5),round(math.sin(math.radians(angle)),5)
  tip=(round(tx+length*dx,4),round(ty+length*dy,4))
  wire((tx,ty),tip);label(net,tip,180 if angle==180 else 0)
for ref,val,mpn,fid,xy,ang,side,nmap,desc in parts:
 instance(ref,val,fid,nmap,bom=not ref.startswith('TP'))
for ref in ('H1','H2'):instance(ref,'M2','MountingHole:MountingHole_2.2mm_M2',{},bom=False)
for i,(net,xy) in enumerate([('GND',pt(286,75)),('VIN_PROT',pt(320,75)),('SENSOR_3V3',pt(355,155))],1):
 ref='#FLG0'+str(i);instance(ref,'PWR_FLAG','',{'1':net},False,False,'power:PWR_FLAG',xy,0)
text('01  MCU / Wi-Fi / native ESPHome API',25,20,2.2,True)
text('02  12–24 V DC SELV  |  reverse polarity and fuse',153,20,2.2,True)
text('03  MLX90640 110° × 75° / filtered supply / I²C',153,88,2.2,True)
text('04  SERVICE  |  3.3 V UART, use external SELV supply',25,176,2.2,True)
text('05  M2 PCB mounting',306,176,2.2,True)
text('TP1 GND  •  TP2 TXD0  •  TP3 RXD0  •  TP4 EN  •  TP5 GPIO0  •  TP6 3V3 sense only',25,217,1.5)
text('BOOT: short TP5 to TP1, pulse TP4 to TP1, release TP5 after reset. Do not feed TP6.',25,223,1.4)
text('Top-view MLX: tab north; pin 1 upper left; see assembly drawing. No ordinary glass or plastic over optic.',153,158,1.4)
text('SDA GPIO4 (pin 8) | SCL GPIO5 (pin 9) | default address 0x33 | 400 kHz',153,164,1.4)
text('SELV only. No 230 V wiring in sensor enclosure. Prototype rev 2.0; verify RF and thermal behavior.',25,237,1.4)
s='(kicad_sch (version 20250114) (generator "eeschema") (generator_version "10.0") (uuid "'+rootid+'") (paper "A3") (title_block (title "Nocte Vipera R2.0 — ceiling thermal presence sensor") (date "2026-12-31") (rev "2.0 EVT") (company "Nocte Systems / Nocte Labs"))\n(lib_symbols\n'+'\n'.join(lib.values())+'\n)\n'+'\n'.join(elements)+f'\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no)\n)'
(H/'Vipera.kicad_sch').write_text(s)
(H/'Vipera.kicad_pro').write_text(json.dumps({'meta':{'filename':'Vipera.kicad_pro','version':1}},indent=2))
