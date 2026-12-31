/* Nocte Vipera Zone Designer – native Home Assistant Lovelace card, MIT */
class ViperaZoneCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({mode:"open"});
    this._live=false; this._busy=false; this._slot=1; this._rotation=0;
    this._dirty=false; this._frame=null; this._draft=null;
  }
  setConfig(config) {
    if(!config?.device || !/^[a-z0-9_]+$/.test(config.device))
      throw new Error("Provide device: nocte_vipera (ESPHome action prefix, underscores)");
    this._config={...config}; this._render();
  }
  set hass(hass) { this._hass=hass; }
  connectedCallback(){ if(this._config&&!this.shadowRoot.firstChild)this._render(); }
  disconnectedCallback(){this._stop();}
  getCardSize(){return 7;}
  _el(id){return this.shadowRoot.getElementById(id);}
  _render(){
    this._stop();
    this.shadowRoot.innerHTML=`
    <style>
      :host{display:block;color:var(--primary-text-color,#182f38)}
      ha-card{padding:18px;border-radius:16px;box-sizing:border-box}
      .head{display:flex;align-items:center;justify-content:space-between;gap:12px}
      h2{font-size:21px;margin:0;font-weight:650;letter-spacing:-.02em}
      .sub{font-size:12px;color:var(--secondary-text-color,#687b81);margin:5px 0 15px}
      .status{font-size:12px;min-height:18px;line-height:1.5;color:var(--secondary-text-color,#687b81);margin:10px 0}
      button,select,input{font:inherit;border:1px solid var(--divider-color,#d7e1df);border-radius:8px;padding:8px 10px;color:var(--primary-text-color,#182f38);background:var(--card-background-color,#fff);box-sizing:border-box}
      button{cursor:pointer;font-size:13px;font-weight:600}
      button:disabled{opacity:.5;cursor:default}
      button.primary{background:#087f71;color:white;border:1px solid #087f71}
      .controls{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:8px 0 12px}
      .canvas-wrap{border-radius:10px;overflow:hidden;background:#101322}
      canvas{display:block;width:100%;height:auto;touch-action:none;cursor:crosshair;image-rendering:pixelated}
      .scale{display:flex;justify-content:space-between;font-size:12px;color:var(--secondary-text-color,#60737a);margin:6px 0}
      .bar{height:8px;border-radius:8px;background:linear-gradient(90deg,#090b21,#401273,#a42d88,#e75f62,#ffb66c,#fff6ba)}
      .edit{border-top:1px solid var(--divider-color,#dce5e2);margin-top:16px;padding-top:13px}
      .grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;align-items:center}
      .grid input,.grid select{width:100%;min-width:0}
      .help{font-size:12px;color:var(--secondary-text-color,#60737a);margin:8px 0}
      .rect{font:12px ui-monospace,monospace;line-height:1.4;margin:8px 0}
      .zones{display:grid;grid-template-columns:repeat(auto-fit,minmax(125px,1fr));gap:6px;margin-top:12px}
      .zone{display:flex;gap:6px;justify-content:space-between;font-size:12px;text-align:left;overflow:hidden}
      .dot{width:8px;height:8px;border-radius:8px;background:#a5b1b5;align-self:center;flex:none}
      .on .dot{background:#0fa88e}
      .selected{outline:2px solid #0fa88e}
      .zone span:first-child{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      @media(max-width:450px){ha-card{padding:12px}.grid{grid-template-columns:1fr}}
    </style>
    <ha-card>
      <div class="head"><h2>Vipera Zone Designer</h2><button class="primary" id="live">Włącz podgląd</button></div>
      <div class="sub">32 × 24 · 16 stref obecności · pomiary lokalne</div>
      <div class="controls"><button id="refresh">Pobierz klatkę</button><button id="rotate">Obrót 0°</button><button id="calibrate">Kalibruj puste pomieszczenie</button></div>
      <div class="canvas-wrap"><canvas id="canvas" width="640" height="480" aria-label="Mapa termiczna, narysuj prostokąt wybranej strefy"></canvas></div>
      <div class="scale"><span>18°C</span><span>36°C</span></div><div class="bar"></div>
      <div class="status" id="status" role="status">Podgląd wyłączony. Włącz go tylko podczas konfiguracji.</div>
      <div class="edit">
        <div class="grid"><select id="slot" aria-label="Numer strefy"></select><input id="name" maxlength="31" aria-label="Nazwa strefy" placeholder="Nazwa strefy"/></div>
        <div class="help">Wybierz strefę, przeciągnij palcem po mapie i zapisz. Nazwa encji w HA pozostaje stabilna; możesz ją zmienić w ustawieniach encji.</div>
        <div class="rect" id="rect">Brak danych</div>
        <div class="controls"><label><input id="enabled" type="checkbox"/> Aktywna strefa</label><button class="primary" id="save" disabled>Zapisz strefę</button><button id="cancel" disabled>Anuluj</button></div>
      </div>
      <div class="zones" id="zones"></div>
    </ha-card>`;
    for(let i=1;i<=16;i++){const o=document.createElement("option");o.value=i;o.textContent="Strefa "+String(i).padStart(2,"0");this._el("slot").append(o);}
    this._el("live").onclick=()=>this._live?this._stop():this._start();
    this._el("refresh").onclick=()=>this._poll();
    this._el("rotate").onclick=()=>{this._rotation=(this._rotation+90)%360;this._el("rotate").textContent="Obrót "+this._rotation+"°";this._draw();};
    this._el("slot").onchange=()=>this._choose(+this._el("slot").value);
    this._el("name").oninput=()=>{if(this._draft){this._draft.name=this._el("name").value;this._edit();}};
    this._el("enabled").onchange=()=>{if(this._draft){this._draft.enabled=this._el("enabled").checked;this._edit();}};
    this._el("cancel").onclick=()=>this._choose(this._slot,true);
    this._el("save").onclick=()=>this._save();
    this._el("calibrate").onclick=()=>this._calibrate();
    const c=this._el("canvas");
    c.onpointerdown=e=>{if(!this._frame?.valid||!this._draft)return;c.setPointerCapture(e.pointerId);this._origin=this._point(e);this._drag(e);};
    c.onpointermove=e=>{if(this._origin)this._drag(e);};
    c.onpointerup=e=>{if(this._origin){this._drag(e);this._origin=null;}};
    c.onpointercancel=()=>{this._origin=null;this._choose(this._slot,true);};
    this._draw();
  }
  _status(s){if(this._el("status"))this._el("status").textContent=s;}
  _start(){this._live=true;this._el("live").textContent="Wyłącz podgląd";this._poll();this._timer=setInterval(()=>{if(!document.hidden&&this.isConnected)this._poll();},750);}
  _stop(){this._live=false;clearInterval(this._timer);this._timer=null;if(this._el("live"))this._el("live").textContent="Włącz podgląd";}
  async _service(action,data={},response=false){
    if(!this._hass?.connection)throw new Error("Brak połączenia z Home Assistant");
    const result=await this._hass.connection.sendMessagePromise({type:"call_service",domain:"esphome",service:this._config.device+"_"+action,service_data:data,return_response:response});
    return result?.response ?? result;
  }
  async _poll(){
    if(this._busy)return;
    this._busy=true;
    try{
      let f=await this._service("get_frame",{},true);
      // HA may wrap response in a device/result object. Reject ambiguous replies.
      if(f && !Array.isArray(f.zones)) {
        const candidates=Object.values(f).filter(v=>v && Array.isArray(v.zones));
        if(candidates.length===1)f=candidates[0];
      }
      if(!f || f.width!==32||f.height!==24||f.zones?.length!==16 || (f.valid&&f.pixels?.length!==768))throw new Error("Niepoprawna odpowiedź get_frame");
      this._frame=f;
      if(!this._dirty)this._choose(this._slot,true);
      this._status(f.calibrating?"Kalibracja w toku – nie wchodź w pole widzenia.":f.valid?"Klatka "+f.seq+" · "+f.zones.filter(z=>z.occupied).length+" aktywne strefy":"Brak aktualnych danych z matrycy.");
      this._draw();this._zoneList();
    }catch(e){this._frame=null;this._draw();this._status("Błąd odczytu: "+e.message);}
    finally{this._busy=false;}
  }
  _choose(n,force=false){
    if(this._dirty&&!force&&!confirm("Odrzucić niezapisane zmiany?")){this._el("slot").value=this._slot;return;}
    this._slot=n;this._dirty=false;this._el("slot").value=n;
    const z=this._frame?.zones?.find(z=>z.slot===n);
    this._draft=z?{...z}:null;
    if(z){this._el("name").value=z.name;this._el("enabled").checked=z.enabled;}
    this._updateEditor();this._draw();this._zoneList();
  }
  _edit(){this._dirty=true;this._updateEditor();this._draw();}
  _updateEditor(){
    const d=this._draft;
    this._el("rect").textContent=d?"x "+d.x+" · y "+d.y+" · "+d.w+" × "+d.h+" px":"Brak danych";
    this._el("save").disabled=!d||!this._dirty||!d.name.trim()||new TextEncoder().encode(d.name).length>31;
    this._el("cancel").disabled=!this._dirty;
  }
  async _save(){
    const d=this._draft;if(!d)return;
    this._el("save").disabled=true;
    try{await this._service("set_zone",{slot:d.slot,x:d.x,y:d.y,w:d.w,h:d.h,enabled:d.enabled,zone_name:d.name},false);this._dirty=false;await this._poll();this._status("Zapisano strefę "+d.slot+" w urządzeniu.");}
    catch(e){this._status("Błąd zapisu: "+e.message);this._updateEditor();}
  }
  async _calibrate(){
    if(!confirm("Pomieszczenie musi być puste przez około 6–10 sekund. Rozpocząć kalibrację?"))return;
    try{await this._service("calibrate_empty",{},false);this._status("Rozpoczęto kalibrację pustego pomieszczenia.");this._poll();}
    catch(e){this._status("Błąd kalibracji: "+e.message);}
  }
  _display(x,y){
    switch(this._rotation){case 90:return [23-y,x];case 180:return [31-x,23-y];case 270:return [y,31-x];default:return [x,y];}
  }
  _fromDisplay(x,y){
    switch(this._rotation){case 90:return [y,23-x];case 180:return [31-x,23-y];case 270:return [31-y,x];default:return [x,y];}
  }
  _dims(){return this._rotation%180?[24,32]:[32,24];}
  _point(e){const c=this._el("canvas"),r=c.getBoundingClientRect(),[w,h]=this._dims();return this._fromDisplay(Math.max(0,Math.min(w-1,Math.floor((e.clientX-r.left)*w/r.width))),Math.max(0,Math.min(h-1,Math.floor((e.clientY-r.top)*h/r.height))));}
  _drag(e){let [x,y]=this._point(e),[a,b]=this._origin;Object.assign(this._draft,{x:Math.min(x,a),y:Math.min(y,b),w:Math.abs(x-a)+1,h:Math.abs(y-b)+1,enabled:true});this._el("enabled").checked=true;this._edit();}
  _color(t){const c=[[9,11,33],[64,18,115],[164,45,136],[231,95,98],[255,182,108],[255,246,186]];const q=Math.min(4.9999,Math.max(0,(t-18)/18*5)),i=Math.floor(q),f=q-i;return "rgb("+c[i].map((x,j)=>Math.round(x+f*(c[i+1][j]-x))).join(",")+")";}
  _draw(){
    const canvas=this._el("canvas");if(!canvas)return;const ctx=canvas.getContext("2d"),[w,h]=this._dims(),s=20;canvas.width=w*s;canvas.height=h*s;ctx.imageSmoothingEnabled=false;
    const f=this._frame;
    ctx.fillStyle="#101322";ctx.fillRect(0,0,canvas.width,canvas.height);
    if(f?.valid&&f.pixels?.length===768){for(let y=0;y<24;y++)for(let x=0;x<32;x++){const [a,b]=this._display(x,y);ctx.fillStyle=this._color(f.pixels[y*32+x]/f.scale);ctx.fillRect(a*s,b*s,s,s);}}
    ctx.strokeStyle="rgba(255,255,255,.09)";ctx.lineWidth=1;ctx.beginPath();for(let x=0;x<=w;x++){ctx.moveTo(x*s,0);ctx.lineTo(x*s,h*s);}for(let y=0;y<=h;y++){ctx.moveTo(0,y*s);ctx.lineTo(w*s,y*s);}ctx.stroke();
    if(!f?.valid){ctx.fillStyle="#b7c7cb";ctx.font="18px sans-serif";ctx.textAlign="center";ctx.fillText("Brak aktualnej klatki",canvas.width/2,canvas.height/2);ctx.textAlign="left";}
    const zones=f?.zones??[];
    for(const z0 of zones){const z=z0.slot===this._slot&&this._draft?this._draft:z0;if(!z.enabled&&z.slot!==this._slot)continue;
      const [a,b]=this._display(z.x,z.y),[c,d]=this._display(z.x+z.w-1,z.y+z.h-1);const xx=Math.min(a,c)*s,yy=Math.min(b,d)*s,ww=(Math.abs(c-a)+1)*s,hh=(Math.abs(d-b)+1)*s;
      const active=f?.valid&&z0.occupied;
      ctx.strokeStyle=z.slot===this._slot?"#ffffff":active?"#4df5ce":"#a8b7c1";ctx.lineWidth=z.slot===this._slot?3:2;ctx.setLineDash(z.slot===this._slot?[]:[7,4]);ctx.strokeRect(xx+1,yy+1,ww-2,hh-2);ctx.setLineDash([]);
      ctx.save();ctx.beginPath();ctx.rect(xx,yy,ww,hh);ctx.clip();ctx.fillStyle="rgba(0,0,0,.66)";ctx.fillRect(xx+3,yy+3,Math.min(ww-6,110),20);ctx.fillStyle="#fff";ctx.font="bold 13px sans-serif";ctx.fillText(String(z.slot).padStart(2,"0")+" "+z.name,xx+7,yy+17);ctx.restore();
    }
  }
  _zoneList(){
    const list=this._el("zones");if(!list)return;list.replaceChildren();
    for(const z of this._frame?.zones??[]){
      const button=document.createElement("button");button.className="zone"+(this._frame.valid&&z.occupied?" on":"")+(z.slot===this._slot?" selected":"");
      const title=document.createElement("span");title.textContent=String(z.slot).padStart(2,"0")+" "+z.name;
      const dot=document.createElement("span");dot.className="dot";button.append(title,dot);button.title=z.enabled?(z.occupied?"Wykryto obecność":"Brak obecności"):"Strefa wyłączona";button.onclick=()=>this._choose(z.slot);list.append(button);
    }
  }
}
if(!customElements.get("vipera-zone-card"))customElements.define("vipera-zone-card",ViperaZoneCard);
window.customCards=window.customCards||[];
window.customCards.push({type:"vipera-zone-card",name:"Nocte Vipera Zone Designer",description:"Thermal map and local presence zones"});
