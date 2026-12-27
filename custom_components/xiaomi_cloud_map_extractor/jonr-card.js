class JonrRoomCard extends HTMLElement {
  static getStubConfig(hass) {
    const ids = Object.keys(hass?.states || {});
    const find = (domain, attr, fallback) => ids.find(id =>
      id.startsWith(domain+".") && hass.states[id].attributes?.[attr] !== undefined &&
      hass.states[id].attributes?.jonr_map_id !== undefined) || fallback;
    const image=find("image","room_points","image.jonr_p20_pro_live_map");
    const entity=hass?.states?.[image]?.attributes?.jonr_control ||
      find("vacuum","room_ids","vacuum.jonr_p20_pro");
    return {entity,image};
  }
  connectedCallback(){
    this.resize = new ResizeObserver(()=>this._positionRoomLabels());
    this.resize.observe(this);
  }
  disconnectedCallback(){this.resize?.disconnect();}
  _positionRoomLabels(){
    if (!this.shadowRoot || !this.$("pins").classList.contains("all")) return;
    const map = this.$("map").getBoundingClientRect();
    if (!map.height) return;
    const pins = this.buttons.filter(({pin})=>!pin.hidden).map(({pin})=>pin);
    const used = pins.map(pin=>pin.getBoundingClientRect());
    for (const pin of pins) {
      const rect=pin.getBoundingClientRect(), tip=pin.firstElementChild;
      const w=tip.offsetWidth,h=tip.offsetHeight;
      const cx=rect.left+rect.width/2, cy=rect.top+rect.height/2;
      const candidates=[];
      for (let d=0;d<=90;d+=h+3){
        for(const y of [rect.top-h-3-d,rect.bottom+3+d]){
          for(const dx of [0,-w/3,w/3,-w/2,w/2]){
            const x=Math.max(map.left+2,Math.min(map.right-w-2,cx-w/2+dx));
            candidates.push([x,y]);
          }
        }
        if(!d)candidates.push([rect.right+3,cy-h/2],[rect.left-w-3,cy-h/2]);
      }
      const [x,y]=candidates.find(([x,y])=>x>=map.left && x+w<=map.right &&
        y>=map.top && y+h<=map.bottom && !used.some(b=>x<b.right+1 && x+w>b.left-1 &&
        y<b.bottom+1 && y+h>b.top-1)) || candidates[0];
      used.push({left:x,right:x+w,top:y,bottom:y+h});
      tip.style.cssText="transform:none;left:"+(x-rect.left-pin.clientLeft)+"px;top:"+(y-rect.top-pin.clientTop)+"px";
    }
  }
  setConfig(config) {
    this.cfg = {entity:"vacuum.jonr_p20_pro", image:"image.jonr_p20_pro_live_map", ...config};
    this.ids = new Set();
    this.points=[];
    this.vac=this.map=null;
    this.signature = null;
    if (this.shadowRoot) return;
    const root = this.attachShadow({mode:"open"});
    this.$ = id => root.getElementById(id);
    root.innerHTML = `
      <style>
        ha-card{display:block;overflow:hidden;letter-spacing:0;font:14px/1.35 Roboto,Arial,sans-serif}
        header,footer,.row{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
        header,footer{padding:12px 14px}
        header{justify-content:space-between}
        small{display:block;color:var(--secondary-text-color);font-size:12px}
        #map{position:relative;background:#15578e;isolation:isolate}
        img{display:block;width:100%;height:auto}
        button,select{font:inherit;color:inherit;background:var(--secondary-background-color);
          border:1px solid var(--divider-color);border-radius:8px;padding:8px;min-height:40px;cursor:pointer}
        button:focus-visible,select:focus-visible{outline:3px solid #faaf34}
        button:disabled{opacity:.5;cursor:default}
        button[aria-pressed=true],#start{background:#007762;color:white;border-color:#007762}
        #view{position:relative;overflow:hidden}
        #zoom{position:absolute;right:5px;bottom:5px}
        #zoom,#tools{display:flex;background:#b9e8ff;color:#113347;border-radius:22px;width:max-content}
        #tools{margin:0 auto 10px}
        #zoom button,#tools button{background:transparent;border:none;width:40px;padding:0}
        #box{position:absolute;pointer-events:none;border:2px solid white;box-sizing:border-box;background:#00ffc746;outline:1px solid #134355}
        #passes{flex:0 0 62px}
        [hidden]{display:none!important}
        #pins button{position:absolute;transform:translate(-50%,-50%) scale(var(--inverse,1));border-radius:50%;
          background:#172d40;color:white;border:1.5px solid white;padding:0;width:25px;height:25px;
          min-height:0;font-size:12px;font-weight:600;box-shadow:0 1px 3px #0005}
        #pins button.active{border-color:#ffce55;box-shadow:0 0 0 2px #ffce55}
        #pins button[aria-pressed=true]{background:#007762;box-shadow:0 0 0 2px #65ffcc;z-index:2}
        #pins span{display:none;position:absolute;top:-25px;left:50%;transform:translateX(-50%);
          background:#112636;color:white;padding:3px 5px;border-radius:4px;white-space:nowrap;
          width:max-content;max-width:110px;text-overflow:ellipsis;overflow:hidden;pointer-events:none}
        #pins .edgeL span{left:-8px;transform:none}
        #pins .edgeR span{left:auto;right:-8px;transform:none}
        #pins .below span{top:26px}
        #pins button:hover,#pins button:focus-visible{z-index:5}
        #pins button:hover span,#pins button:focus-visible span,#pins.all span{display:block}
        #pins.all span{font-size:11px}
        #stats{display:flex;justify-content:space-around;text-align:center;padding:10px 0;
          font-variant-numeric:tabular-nums;border-bottom:1px solid var(--divider-color)}
        section{padding:12px 14px 0}
        .row{justify-content:space-between}
        #rooms{display:flex;flex-wrap:wrap;gap:6px;padding-top:10px}
        #rooms button{font-size:13px;overflow-wrap:anywhere;max-width:100%}
        #selection,#msg{font-size:13px;overflow-wrap:anywhere;margin-top:8px}
        select{min-width:0;max-width:100%;flex:1 1 165px}
        #start{flex:1 0 auto;font-weight:600}
        #msg:empty{display:none}
        ha-icon{--mdc-icon-size:18px}
      </style>
      <ha-card>
        <header><div><strong>Robby</strong><small id="status"></small></div>
          <button id="names" aria-pressed="false"><ha-icon icon="mdi:tag-text-outline"></ha-icon> Namen</button>
        </header>
        <div id="view"><div id="map"><img draggable="false" alt="Live-Karte"><div id="pins"></div><div id="box" hidden></div></div><div id="zoom"></div></div>
        <div id="stats"><div><small>Akku</small><b id="battery"></b></div>
          <div><small>Fläche</small><b id="area"></b></div><div><small>Dauer</small><b id="time"></b></div></div>
        <section>
          <div class="row"><button id="zone">Zone</button><strong id="count"></strong>
            <button id="all">Alle</button><button id="clear" title="Auswahl löschen" aria-label="Auswahl löschen"><ha-icon icon="mdi:close"></ha-icon></button></div>
          <div id="selection"></div>
          <details id="list"><summary>Raumliste</summary><div id="rooms"></div></details>
          <div id="msg" role="status"></div>
        </section>
        <footer><select id="mode" aria-label="Reinigungsmodus">
          <option value="sweep">Saugen</option><option value="mop">Wischen</option>
          <option value="both">Saugen &amp; Wischen</option>
          <option value="sweep_then_mop">Erst saugen, dann wischen</option>
        </select><select id="passes" aria-label="Durchgänge"><option value="1">1×</option><option value="2">2×</option></select>
        <button id="start" disabled><ha-icon icon="mdi:play"></ha-icon> Start</button></footer>
        <div id="tools"></div>
        <footer><select id="fan" aria-label="Saugleistung"></select>
        <select id="water" aria-label="Wasser"><option value="low">Wasser: Niedrig</option><option value="mid">Wasser: Mittel</option><option value="high">Wasser: Hoch</option></select></footer>
      </ha-card>`;
    const icon=(parent,id,title,symbol,action)=>{
      const btn=document.createElement("button");
      btn.id=id; btn.title=title; btn.setAttribute("aria-label",title);
      btn.innerHTML='<ha-icon icon="mdi:'+symbol+'"></ha-icon>';
      btn.onclick=action;
      this.$(parent).append(btn);
    };
    let zoom=1;
    for(const [id,title,symbol,step] of [["reset","Gesamtansicht","image-filter-center-focus",0],
        ["minus","Verkleinern","magnify-minus",-.25],["plus","Vergrößern","magnify-plus",.25]]){
      icon("zoom",id,title,symbol,()=>{
        zoom=step?Math.min(3,Math.max(1,zoom+step)):1;
        this.$("map").style.transform="scale("+zoom+")";
        this.$("pins").style.setProperty("--inverse",1/zoom);
        this._positionRoomLabels();
      });
    }
    for(const [id,title,symbol] of [["resume","Fortsetzen","play"],["pause","Pause","pause"],
        ["stop","Stopp","stop"],["return_to_base","Zur Station","home-import-outline"]]){
      icon("tools",id,title,symbol,()=>this._send("vacuum",id==="resume"?"start":id));
    }
    this.$("fan").onchange=e=>this._send("vacuum","set_fan_speed",{fan_speed:e.target.value});
    this.$("water").onchange=e=>this._send("xiaomi_cloud_map_extractor","set_water_level",{level:e.target.value});
    this.$("zone").onclick=()=>{
      this.zoning=!this.zoning;
      this.$("clear").click();
    };
    this.$("map").onclick=e=>{
      if(!this.zoning || this.busy || !this.geometry)return;
      const r=this.$("map").getBoundingClientRect();
      if(this.points.length===2)this.points=[];
      this.points.push([(e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height]);
      this.update();
    };
    this.$("names").onclick = () => {
      const on = this.$("pins").classList.toggle("all");
      this.$("names").setAttribute("aria-pressed", String(on));
      if(on) this._positionRoomLabels();
      else for(const tip of root.querySelectorAll("#pins span")) tip.removeAttribute("style");
    };
    this.$("all").onclick = () => {this.ids = new Set(Object.keys(this.rooms)); this.update();};
    this.$("clear").onclick = () => {this.ids.clear(); this.points=[]; this.update();};
    this.$("start").onclick = () => this.start();
  }
  getCardSize(){return 12;}
  async _send(domain,action,args={}){
    this.$("msg").textContent="";
    try {await this.h.callService(domain,action,{entity_id:this.cfg.entity,...args});}
    catch(e){this.$("msg").textContent=e.message || "Befehl fehlgeschlagen";}
  }
  _zone(){
    if(this.points.length!==2 || !this.geometry)return null;
    const [left,top,w,h,angle]=this.geometry;
    const [[a,b],[c,d]]=this.points.map(([x,y])=>{
      const [u,v]=[[x,y],[1-y,x],[1-x,1-y],[y,1-x]][angle/90];
      return [left+Math.round(u*(w-1)),top+Math.round(v*(h-1))];
    });
    return a===c || b===d ? null :
      {x1:Math.min(a,c),y1:Math.min(b,d),x2:Math.max(a,c),y2:Math.max(b,d)};
  }
  set hass(hass) {
    this.h = hass;
    if (!this.cfg) return;
    const vac = hass.states[this.cfg.entity], map = hass.states[this.cfg.image];
    if (vac === this.vac && map === this.map) return;
    this.vac = vac; this.map = map;
    const a = vac?.attributes || {}, b = map?.attributes || {};
    const speeds=a.fan_speed_list || [];
    if(speeds.length)this.$("fan").replaceChildren(...speeds.map(s=>new Option("Saugen: "+s,s)));
    this.$("fan").value=a.fan_speed || "";
    this.$("fan").disabled=!speeds.length;
    this.$("water").value=["low","mid","high"][a.water_level_raw] || "";
    const frame=b.zone_frame;
    this.geometry=Array.isArray(frame) && frame.length===5 && frame.every(Number.isInteger)
      && [0,90,180,270].includes(frame[4]) ? frame : null;
    const img = this.shadowRoot.querySelector("img");
    const url = b.entity_picture || (b.access_token ?
      "/api/image_proxy/"+this.cfg.image+"?token="+encodeURIComponent(b.access_token) : null);
    if (url && this.frame !== url+map.state) {
      this.frame = url+map.state;
      img.src = (url.startsWith("/") ? hass.hassUrl(url) : url)+(url.includes("?")?"&":"?")+"v=1.0-"+encodeURIComponent(map.state);
    }
    this.$("status").textContent = a.status_de || vac?.state || "Nicht verfügbar";
    this.$("battery").textContent = (a.battery ?? "–")+" %";
    this.$("area").textContent = (a.clean_area ?? "–")+" m²";
    this.$("time").textContent = a.clean_time_label || "–";
    this.mapId = b.jonr_map_id;
    this.ready = !!url && !!this.mapId && this.mapId===a.jonr_map_id &&
      (!b.jonr_control || b.jonr_control===this.cfg.entity) &&
      !!b.room_points && !["unknown","unavailable"].includes(map.state);
    this.rooms = Object.fromEntries(Object.entries(a.room_ids || {}).filter(([id]) =>
      Object.hasOwn(b.rooms || {},id) && Number.isInteger(+id) && +id>=3 && +id<=63));
    const signature = JSON.stringify([this.cfg.entity,this.mapId,this.rooms,this.geometry]);
    if (signature !== this.signature) {
      this.signature = signature;
      this.points=[];
      this.ids.clear();
      this.$("rooms").replaceChildren();
      this.$("pins").replaceChildren();
      this.buttons = [];
      for (const [id,label] of Object.entries(this.rooms)) {
        const name = label===id ? "Raum "+id : label;
        const pin = document.createElement("button"), item = document.createElement("button");
        const tip = document.createElement("span");
        pin.textContent = id;
        tip.textContent = name;
        pin.append(tip);
        pin.setAttribute("aria-label",id+" "+name);
        item.textContent = id+" · "+name;
        pin.onclick = item.onclick = () => {
          if (this.busy) return;
          if (!this.ids.delete(id)) this.ids.add(id);
          this.$("msg").textContent = "";
          this.update();
        };
        this.$("pins").append(pin);
        this.$("rooms").append(item);
        this.buttons.push({id,pin,item});
      }
    }
    for (const {id,pin} of this.buttons) {
      const pos = b.room_points?.[id];
      pin.hidden = !pos;
      if (!pos) continue;
      const [x,y] = pos;
      pin.style.left = x+"%"; pin.style.top = y+"%";
      pin.className = (x<22?"edgeL":x>78?"edgeR":"")+(y<12?" below":"")+
        (vac.state==="cleaning" && +id===b.jonr_room?" active":"");
    }
    this.update();
    this._positionRoomLabels();
  }
  update(){
    for (const {id,pin,item} of this.buttons || []) {
      for (const el of [pin,item]) el.setAttribute("aria-pressed",String(this.ids.has(id)));
    }
    this.$("count").textContent = this.ids.size+" / "+Object.keys(this.rooms).length+" Räume";
    this.$("selection").textContent = !this.ready ? "Warte auf passende Live-Karte …" :
      [...this.ids].map(id=>this.rooms[id]).join(" → ");
    const zone=!!this.zoning;
    this.$("zone").setAttribute?.("aria-pressed",String(zone));
    this.$("zone").disabled=!!this.busy || (!zone && !this.geometry);
    for(const id of ["pins","names","all","list"])this.$(id).hidden=zone;
    const box=this.$("box");
    box.hidden=!zone || !this.points.length;
    if(zone){
      this.$("count").textContent="Zone";
      this.$("selection").textContent=["Erste Ecke","Zweite Ecke",this._zone()?"Zone markiert":"Zone zu klein"][this.points.length];
      if(this.points.length){
        const [[x,y],[u,v]=[x,y]]=this.points;
        Object.assign(box.style,{left:Math.min(x,u)*100+"%",top:Math.min(y,v)*100+"%",
          width:Math.abs(x-u)*100+"%",height:Math.abs(y-v)*100+"%"});
      }
    }
    const state=this.vac?.state;
    this.$("resume").hidden=state!=="paused";
    this.$("pause").hidden=state==="paused";
    this.$("pause").disabled=state!=="cleaning";
    this.$("stop").disabled=!["cleaning","paused","returning"].includes(state);
    this.$("return_to_base").disabled=!["cleaning","idle","paused"].includes(state);
    for (const id of ["clear","all","mode","passes"]) this.$(id).disabled = !!this.busy;
    this.$("start").disabled = !!this.busy || !this.ready || !(zone?this._zone():this.ids.size) ||
      !["idle","docked"].includes(this.vac?.state);
  }
  async start(){
    if (this.$("start").disabled) return;
    this.busy=true; this.update();
    this.$("msg").textContent="Auftrag wird übermittelt …";
    try {
      await this.h.callService("xiaomi_cloud_map_extractor",this.zoning?"clean_zone":"clean_rooms",{
        entity_id:this.cfg.entity, map_id:this.mapId, passes:Number(this.$("passes").value),
        ...(this.zoning?this._zone():{room_ids:[...this.ids].map(Number)}),
        mode:this.$("mode").value
      });
      this.ids.clear();
      this.points=[];
      this.$("msg").textContent="Auftrag übermittelt";
    } catch (e) {
      this.$("msg").textContent=e.message || "Auftrag fehlgeschlagen";
    } finally { this.busy=false; this.update(); }
  }
}
if (!customElements.get("jonr-room-card")) customElements.define("jonr-room-card", JonrRoomCard);
window.customCards = window.customCards || [];
if (!window.customCards.some(card=>card.type==="jonr-room-card")) {
  window.customCards.push({type:"jonr-room-card", name:"JONR P20 Pro",
    description:"Live-Karte mit Raumauswahl und Reinigungsmodus", preview:true});
}
