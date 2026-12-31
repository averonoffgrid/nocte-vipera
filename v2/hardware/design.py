#!/usr/bin/env python3
"""Regenerate Vipera R2.0 hardware; run with KiCad's Python (/usr/bin/python3)."""
import math,json,csv,uuid
from pathlib import Path
import pcbnew as p
H=Path(__file__).resolve().parent
LIB=Path('/usr/share/kicad/footprints')
CENTER=(100.,100.)
def V(x,y): return p.VECTOR2I(p.FromMM(x+CENTER[0]),p.FromMM(y+CENTER[1]))
def v(x,y): return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def mm(pt): return (round(p.ToMM(pt.x)-CENTER[0],4),round(p.ToMM(pt.y)-CENTER[1],4))
board=p.BOARD();board.SetCopperLayerCount(4);board.GetDesignSettings().SetBoardThickness(p.FromMM(1.0))
nets={}
for n in ['GND','VIN','VIN_FUSED','VIN_PROT','3V3','SENSOR_3V3','SDA','SCL','EN','BOOT','UART_TX','UART_RX']:
 net=p.NETINFO_ITEM(board,'/'+n);board.Add(net);nets[n]=net
GND_PINS=[1,2,42,43,*range(46,66)]
s3={str(i):'GND' for i in GND_PINS}
s3.update({'3':'3V3','4':'BOOT','8':'SDA','9':'SCL','39':'UART_TX','40':'UART_RX','45':'EN'})
nc_names={'5': 'unconnected-(U1-IO1-Pad5)', '6': 'unconnected-(U1-IO2-Pad6)', '7': 'unconnected-(U1-IO3-Pad7)', '10': 'unconnected-(U1-IO6-Pad10)', '11': 'unconnected-(U1-IO7-Pad11)', '12': 'unconnected-(U1-IO8-Pad12)', '13': 'unconnected-(U1-IO9-Pad13)', '14': 'unconnected-(U1-IO10-Pad14)', '15': 'unconnected-(U1-IO11-Pad15)', '16': 'unconnected-(U1-IO12-Pad16)', '17': 'unconnected-(U1-IO13-Pad17)', '18': 'unconnected-(U1-IO14-Pad18)', '19': 'unconnected-(U1-IO15-Pad19)', '20': 'unconnected-(U1-IO16-Pad20)', '21': 'unconnected-(U1-IO17-Pad21)', '22': 'unconnected-(U1-IO18-Pad22)', '25': 'unconnected-(U1-IO21-Pad25)', '26': 'unconnected-(U1-IO26-Pad26)', '28': 'unconnected-(U1-IO33-Pad28)', '29': 'unconnected-(U1-IO34-Pad29)', '31': 'unconnected-(U1-IO35-Pad31)', '32': 'unconnected-(U1-IO36-Pad32)', '33': 'unconnected-(U1-IO37-Pad33)', '34': 'unconnected-(U1-IO38-Pad34)', '35': 'unconnected-(U1-IO39-Pad35)', '36': 'unconnected-(U1-IO40-Pad36)', '37': 'unconnected-(U1-IO41-Pad37)', '38': 'unconnected-(U1-IO42-Pad38)', '41': 'unconnected-(U1-IO45-Pad41)', '44': 'unconnected-(U1-IO46-Pad44)', '27': 'unconnected-(U1-IO47-Pad27)', '30': 'unconnected-(U1-IO48-Pad30)', '24': 'unconnected-(U1-USB_D+-Pad24)', '23': 'unconnected-(U1-USB_D--Pad23)'}
for pin,n in nc_names.items():
 net=p.NETINFO_ITEM(board,n);board.Add(net);nets[n]=net
 s3[pin]=n
# ref, value, manufacturer part, footprint, position, rotation, side, nets, description
parts=[
 ('U1','ESP32-S3-MINI-1-N8','ESP32-S3-MINI-1-N8','RF_Module:ESP32-S2-MINI-1',(0,-15.8),0,'F',s3,'MCU module 8 MB flash, PCB antenna'),
 ('U2','MLX90640ESF-BAA-000-TU','MLX90640ESF-BAA-000-TU','Vipera:MLX90640_BAA_TO39',(0,0),0,'F',{'1':'SDA','2':'SENSOR_3V3','3':'GND','4':'SCL'},'Bare 110x75 deg IR array, THT selective solder'),
 ('U3','R-78K3.3-1.0','R-78K3.3-1.0','Vipera:RECOM_R78K_SIP3',(0,15),0,'B',{'1':'VIN_PROT','2':'GND','3':'3V3'},'4.5-36 V input, 3.3 V/1 A, non-isolated'),
 ('J1','12-24 V DC','WIRES 22 AWG','Vipera:Wire_Pads_2P_4.6',( -15,13),0,'F',{'1':'VIN','2':'GND'},'SELV input, solder pigtail to back, strain relief'),
 ('F1','500mA 63V','F1206FA0500V063TM','Fuse:Fuse_1206_3216Metric',(-13.6,9),0,'F',{'1':'VIN','2':'VIN_FUSED'},'AEM 1206 63VDC fuse'),
 ('D1','SS36','SS36','Diode_SMD:D_SMA',(-6.7,10.8),180,'F',{'1':'VIN_PROT','2':'VIN_FUSED'},'60V Schottky, reverse polarity'),
 ('C1','33uF 50V','UWT1H330MCL1GS','Capacitor_SMD:CP_Elec_6.3x7.7',(-11.5,4.5),0,'B',{'1':'VIN_PROT','2':'GND'},'Input bulk 6.3x7.7mm'),
 ('C2','22uF 10V','GRM31CR71A226KE15L','Capacitor_SMD:C_1206_3216Metric',(-11.5,-17.2),0,'F',{'1':'3V3','2':'GND'},'ESP supply bulk'),
 ('C3','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(-11,-14.5),0,'F',{'1':'3V3','2':'GND'},'MCU decoupling'),
 ('R1','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(-13.8,-11.5),0,'F',{'1':'3V3','2':'BOOT'},'GPIO0 pull-up'),
 ('R2','10k','RC0603FR-0710KL','Resistor_SMD:R_0603_1608Metric',(11.5,-17),0,'F',{'1':'EN','2':'3V3'},'EN pull-up'),
 ('C4','1uF','GRM188R71C105KA12D','Capacitor_SMD:C_0603_1608Metric',(11.5,-14.5),0,'F',{'1':'EN','2':'GND'},'EN RC delay'),
 ('R3','2.2k','RC0603FR-072K2L','Resistor_SMD:R_0603_1608Metric',(-10,-5.7),0,'F',{'1':'SENSOR_3V3','2':'SDA'},'I2C pull-up'),
 ('R4','2.2k','RC0603FR-072K2L','Resistor_SMD:R_0603_1608Metric',(-10,-2.8),0,'F',{'1':'SENSOR_3V3','2':'SCL'},'I2C pull-up'),
 ('FB1','600R @100MHz','BLM18AG601SN1D','Resistor_SMD:R_0603_1608Metric',(-7.6,3),0,'F',{'1':'3V3','2':'SENSOR_3V3'},'Ferrite bead; remove if rail noise/voltage out of spec'),
 ('C5','10uF 10V','GRM31CR71A106KA01L','Capacitor_SMD:C_1206_3216Metric',(-4.2,6.8),0,'F',{'1':'SENSOR_3V3','2':'GND'},'MLX local bulk'),
 ('C6','100nF','GRM188R71C104KA01D','Capacitor_SMD:C_0603_1608Metric',(1.5,6.8),0,'F',{'1':'SENSOR_3V3','2':'GND'},'MLX local bypass'),
 ('C7','22uF 10V','GRM31CR71A226KE15L','Capacitor_SMD:C_1206_3216Metric',(6.5,13),0,'F',{'1':'3V3','2':'GND'},'Regulator output bulk'),
]
for n,net,xy in [(1,'GND',(14,-8)),(2,'UART_TX',(14,-4.5)),(3,'UART_RX',(14,-1)),(4,'EN',(14,2.5)),(5,'BOOT',(14,6)),(6,'3V3',(14,9.5))]:
 parts.append((f'TP{n}',net,'DNP pogo pad','TestPoint:TestPoint_Pad_D2.0mm',xy,0,'F',{'1':net},'UART service, 3V3 sense only'))
# custom footprints
def fragment_foot(name,items,desc):
 t=f'(footprint "Vipera:{name}" (version 20240108) (generator pcbnew) (layer "F.Cu") (descr "{desc}")\n'
 t+='(property "Reference" "REF**" (at 0 -6) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))\n(property "Value" "'+name+'" (at 0 7) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))\n'
 (H/'Vipera.pretty'/(name+'.kicad_mod')).write_text(t+items+'\n)\n')
def line(a,b,layer='F.SilkS',w=.12):
 return f'(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {w}) (type solid)) (layer "{layer}"))\n'
def rect(x1,y1,x2,y2,layer):
 return f'(fp_rect (start {x1} {y1}) (end {x2} {y2}) (stroke (width 0.1) (type solid)) (fill none) (layer "{layer}"))\n'
def circ(r,layer):
 return f'(fp_circle (center 0 0) (end {r} 0) (stroke (width 0.12) (type solid)) (fill none) (layer "{layer}"))\n'
def pad(num,x,y,d,drill,shape='circle'):
 return f'(pad "{num}" thru_hole {shape} (at {x:.4f} {y:.4f}) (size {d} {d}) (drill {drill}) (layers "*.Cu" "*.Mask"))\n'
a=2.92*math.sin(math.pi/8);b=2.92*math.cos(math.pi/8)
s=circ(4.8,'F.SilkS')+circ(4.65,'F.Fab')+circ(5.3,'F.CrtYd')+line((-.4,-4.8),(-.4,-5.2))+line((-.4,-5.2),(.4,-5.2))+line((.4,-5.2),(.4,-4.8))
for n,x,y in [(1,-a,-b),(2,-a,b),(3,a,b),(4,a,-b)]: s+=pad(n,x,y,1.55,.8,'rect' if n==1 else 'circle')
fragment_foot('MLX90640_BAA_TO39',s,'Melexis TO39 5.84 mm PCD, 45 degree paired leads; top view tab north, pin 1 upper left')
s=rect(-5.75,-2.0,5.75,5.55,'F.Fab')+rect(-5.98,-2.23,5.98,5.78,'F.CrtYd')+rect(-5.85,-2.10,5.85,5.65,'F.SilkS')
for n,x in [(1,-2.54),(2,0),(3,2.54)]:s+=pad(n,x,0,1.85,1.0,'rect' if n==1 else 'circle')
fragment_foot('RECOM_R78K_SIP3',s,'RECOM R-78K-1.0 11.5x7.55 body, 2.54 pitch')
s=rect(-3.9,-1.7,3.9,1.7,'F.CrtYd')+pad(1,-2.3,0,2.1,1.05,'rect')+pad(2,2.3,0,2.1,1.05)
fragment_foot('Wire_Pads_2P_4.6',s,'SELV 2 lead wire solder pads, red pin 1 black pin 2')
# create schematic IDs and board reference path
rootid=str(uuid.uuid5(uuid.NAMESPACE_DNS,'nocte.vipera.r2.schema'))
def ident(name): return str(uuid.uuid5(uuid.NAMESPACE_DNS,'nocte.vipera.r2.'+name))
P={}
def get_foot(fid):
 lib,name=fid.split(':');ld=H/'Vipera.pretty' if lib=='Vipera' else LIB/(lib+'.pretty')
 f=p.FootprintLoad(str(ld),name);f.SetFPID(p.LIB_ID(lib,name));return f
for ref,val,mpn,fid,pos,ang,side,nmap,desc in parts:
 f=get_foot(fid); f.SetReference(ref);f.SetValue(val);f.SetPosition(V(*pos));board.Add(f)
 if side=='B': f.Flip(V(*pos),False)
 f.SetOrientationDegrees(ang)
 # flipped footprint may retain assigned B side, with orientation based on KiCad
 f.SetPath(p.KIID_PATH('/'+rootid+'/'+ident(ref)))
 f.Reference().SetTextSize(v(.8,.8)); f.Reference().SetTextThickness(p.FromMM(.12));f.Value().SetVisible(False)
 if ref.startswith('TP'): f.Reference().SetVisible(False)
 if ref=='U2': f.Reference().SetPosition(V(5.5,2.0))
 if ref=='C3': f.Reference().SetPosition(V(-12.4,-12.7))
 if ref=='C6': f.Reference().SetPosition(V(1.5,8.6))
 if ref=='C5': f.Reference().SetPosition(V(-4.2,5.25))
 for pad_ in f.Pads():
  n=nmap.get(pad_.GetNumber())
  if n:pad_.SetNet(nets[n])
 P[ref]=f
# mounting NPTH holes, not connected, 2.4 mm
for ref,xy in [('H1',(-19,0)),('H2',(19,0))]:
 f=get_foot('MountingHole:MountingHole_2.2mm_M2');f.SetReference(ref);f.SetValue('M2');f.SetPosition(V(*xy));f.SetPath(p.KIID_PATH('/'+rootid+'/'+ident(ref)));f.Reference().SetVisible(False);f.Value().SetVisible(False);board.Add(f);P[ref]=f
# Board outline: Ø50, flat y=-21.25 for antenna protrusion
R=25;yy=-21.25
a0=math.asin(yy/R)
points=[(R*math.cos(a0+i*((math.pi-a0)-a0)/100),R*math.sin(a0+i*((math.pi-a0)-a0)/100)) for i in range(101)]
for a,b in zip(points,points[1:]+points[:1]):
 sh=p.PCB_SHAPE(board);sh.SetShape(p.SHAPE_T_SEGMENT);sh.SetStart(V(*a));sh.SetEnd(V(*b));sh.SetLayer(p.Edge_Cuts);sh.SetWidth(p.FromMM(.05));board.Add(sh)
def getpad(ref,n):
 return [pad for pad in P[ref].Pads() if pad.GetNumber()==str(n)][0]
def pt(ref,n): return mm(getpad(ref,n).GetPosition())
def seg(net,layer,a,b,width=.25):
 if a==b:return
 tr=p.PCB_TRACK(board);tr.SetStart(V(*a));tr.SetEnd(V(*b));tr.SetWidth(p.FromMM(width));tr.SetLayer(layer);tr.SetNet(nets[net]);board.Add(tr)
def path(net,layer,points,width=.25):
 for a,b in zip(points,points[1:]):seg(net,layer,a,b,width)
F=p.F_Cu; B=p.B_Cu; I=p.In2_Cu; G=p.In1_Cu
def via(net,xy,d=.6,drill=.3):
 q=p.PCB_VIA(board);q.SetPosition(V(*xy));q.SetWidth(p.FromMM(d));q.SetDrill(p.FromMM(drill));q.SetViaType(p.VIATYPE_THROUGH);q.SetLayerPair(F,B);q.SetNet(nets[net]);board.Add(q)
def label(t,xy,layer=p.F_SilkS,size=.8,rot=0):
 s=p.PCB_TEXT(board);s.SetText(t);s.SetPosition(V(*xy));s.SetLayer(layer);s.SetTextSize(v(size,size));s.SetTextThickness(p.FromMM(.12));s.SetTextAngle(p.EDA_ANGLE(rot,p.DEGREES_T));board.Add(s)
# Routing supplied separately below after footprint position check
exec((H/'routes.py').read_text())
if __name__=='__main__':
 for ref,f in P.items():
  print(ref,[(pad.GetNumber(),mm(pad.GetPosition()),pad.GetNetname()) for pad in f.Pads() if pad.GetNetname()])
 p.SaveBoard(str(H/'Vipera.kicad_pcb'),board)
