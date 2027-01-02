// The mark of furb as a thing of fur: strands on the strokes of the logo, lit, blown by wind and brushed by the pointer.
// The strokes of the logo as in its svg, with y upwards: the ring, the bow with its two arcs, the leg. Each piece knows its length, its point at a length and its point nearest to another one
const mix = (a,b,u) => [a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u], off = (a,b) => (a[0]-b[0])**2+(a[1]-b[1])**2;
const line = (a,b) => { const l = Math.sqrt(off(a,b)); return {l, at: s => mix(a,b,s/l), near: p => mix(a,b,Math.max(0,Math.min(1,((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/l/l)))}; };
const arc = (c,r,from,turn) => { const on = f => [c[0]+r*Math.cos(f), c[1]+r*Math.sin(f)], way = Math.sign(turn), l = r*Math.abs(turn), a = on(from), b = on(from+turn), full = 2*Math.PI;
  return {l, at: s => on(from+way*s/r), near: p => { const f = Math.atan2(p[1]-c[1],p[0]-c[0]); return ((f-from)*way%full+full)%full <= Math.abs(turn) ? on(f) : off(p,a)<off(p,b) ? a : b; }}; };
const bow = (a,b,r,way) => { const w = Math.sqrt(off(a,b)), h = way*Math.sqrt(r*r-w*w/4)/w, c = [(a[0]+b[0])/2-(b[1]-a[1])*h, (a[1]+b[1])/2+(b[0]-a[0])*h]; return arc(c,r,Math.atan2(a[1]-c[1],a[0]-c[0]),way*2*Math.asin(w/2/r)); };
const STROKES = [[arc([0,0],100,0,-2*Math.PI)], [bow([-99.7,7.3],[-8,20.9],47.5,-1), line([-8,20.9],[8,-20.9]), bow([8,-20.9],[99.7,-7.3],47.5,1)], [line([0,0],[-27,-46.8])]];
const SEG = 8, GRID = 96, SPAN = 135;
const VS = `#version 300 es
precision highp float; precision highp sampler2D;
in vec3 p, n, g, c; in vec4 r;
uniform mat3 R; uniform vec4 view; uniform vec3 key, rim, spin; uniform float time, len, wide, px, shake, high;
uniform sampler2D brush, field;
out vec3 T, V, N; out float t, lit, glow; flat out vec4 q; out vec2 at;
float noise(vec3 x){ return sin(x.x*1.7+sin(x.y*1.3+x.z))*sin(x.y*1.9+sin(x.z*1.1+x.x*.7)); }
void main(){
  t = float(gl_VertexID/2)/${SEG}.; float side = float(gl_VertexID&1)*2.-1.;
  vec2 uv = p.xy/${SPAN}./2.+.5; vec3 P = p;
  vec3 b = textureLod(brush, uv, 0.).xyz;
  float gust = noise(vec3(P.xy*.014-vec2(time*.55,time*.2), time*.25));
  float ripple = noise(vec3(P.xy*.05-vec2(time*1.3,-time*.4), time*.5+r.x*.6));
  vec3 wind = (vec3(.8,.25,.2)*gust*.5 + vec3(.3,-.35,.2)*ripple*.22)*(.7+.6*r.y);
  vec3 down = transpose(R)*vec3(0.,-.42,0.);
  vec3 drag = cross(p/100., spin)*1.6;
  vec3 B = g*.55 + (vec3(r.x,r.y,r.z)-.5)*.75 + wind + down + drag + b + shake*vec3(sin(time*46.+p.y*.05),cos(time*41.+p.x*.05),0.)*.5;
  B -= n*min(0., dot(B,n)+.55);
  float L = len*(.62+.55*r.w);
  float s = 1./sqrt(1.+dot(B,B)*.75);
  vec3 o = p + s*L*(n*t + B*t*t) + c*t*t*.72;
  vec3 tan = normalize(n + 2.*B*t + c*t*1.4/L);
  lit = 1.; vec3 from = p + n*len*.55;
  for(int i=1;i<7;i++){ float h=float(i)*float(i)*2.6; vec3 x=from+transpose(R)*key*h; float d=textureLod(field,x.xy/${SPAN}./2.+.5,0.).x; d=sqrt(d*d+x.z*x.z)-10.5; lit=min(lit, clamp(.5+d/(2.+h*.5),0.,1.)); }
  vec3 O = R*o; T = R*tan; N = R*n; V = normalize(vec3(view.xy*0.,view.z)-O);
  float far = view.z-O.z;
  float w = max(wide*(.75+.5*r.y)*(1.-pow(t,2.2)*.88), px*far*.32);
  O += normalize(cross(T,V))*side*w;
  q = r; at = P.xy/100.;
  gl_Position = vec4(view.x*O.x + view.w*far, view.y*O.y + high*far, (far-view.z)/400.*far*.9, far);
}`;
const FS = `#version 300 es
precision highp float;
in vec3 T, V, N; in float t, lit, glow; flat in vec4 q; in vec2 at; out vec4 color;
uniform vec3 key, rim, root, mid, tip, tip2, sheen, band; uniform float time, amb, gloss, vivid;
void main(){
  vec3 t3 = normalize(T), v = normalize(V), nb = normalize(N + t3*.35);
  float wrap = clamp((dot(nb,key)+.42)/1.42,0.,1.); wrap*=wrap;
  float sl = sqrt(max(0.,1.-pow(dot(t3,key),2.)));
  float sh = mix(.22,1.,lit);
  float face = max(0.,dot(normalize(N),v)); float ao = mix(.2+.45*face,1.,smoothstep(0.,.8,t));
  float m = clamp(.5+.5*dot(at,normalize(vec2(.75,-.65)))+(q.z-.5)*.22,0.,1.);
  vec3 end = mix(tip,tip2,smoothstep(.15,.85,m));
  vec3 base = mix(mix(root,mid,face*.6), mix(mid*mix(vec3(1.),end,.35),end,smoothstep(.3,1.,t)), smoothstep(.0,.55,t))*(.82+.36*q.x);
  vec3 h = normalize(key+v), h2 = normalize(rim+v);
  float s1 = pow(sqrt(max(0.,1.-pow(dot(normalize(t3+nb*(.12+.2*(q.y-.5))),h),2.))), 90.);
  float s2 = pow(sqrt(max(0.,1.-pow(dot(normalize(t3-nb*.14),h),2.))), 18.);
  float edge = pow(1.-max(0.,dot(normalize(N),v)),2.5);
  float back = pow(max(0.,dot(nb,rim)+.3),2.);
  vec3 col = base*(amb*ao*(.55+.45*nb.y) + 1.75*wrap*sl*sh*ao);
  col += gloss*(vec3(1.)*s1*.5*wrap*sh + end*s2*.5*wrap*sh)*ao*smoothstep(.1,.5,t);
  col += sheen*(edge*.35*ao + back*edge*.9*t);
  float run = fract(dot(at,vec2(-.62,-.5))*.24+time*.085);
  col += band*(smoothstep(.5,.86,run)*smoothstep(1.,.86,run))*.8*smoothstep(.25,1.,t)*(.35+.9*wrap);
  float Y = dot(col,vec3(.3,.55,.15)); col *= (1.+Y*.1)/(1.+Y*.5); col = mix(vec3(dot(col,vec3(.3,.55,.15))),col,vivid); col = mix(col,vec3(1.),clamp((max(col.r,max(col.g,col.b))-1.)*.35,0.,.6));
  color = vec4(pow(max(col,0.),vec3(1./2.2)),1.);
}`;
const TV = `#version 300 es
precision highp float; in vec3 p; uniform mat3 R; uniform vec4 view; uniform float high; void main(){ vec3 O=R*p; float far=view.z-O.z; gl_Position=vec4(view.x*O.x+view.w*far,view.y*O.y+high*far,(far-view.z)/400.*far*.9,far); }`;
const TF = `#version 300 es
precision highp float; out vec4 color; uniform vec3 root; void main(){ color=vec4(pow(root*.35,vec3(1./2.2)),1.); }`;
const hex = s => [1,3,5].map(i => Math.pow(parseInt(s.slice(i,i+2),16)/255, 2.2));
const unit = v => { const l = Math.hypot(...v); return v.map(x => x/l); };
const cross = (a,b) => [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]];

function lines(){
  return STROKES.map(parts => { const l = parts.reduce((a,x) => a+x.l,0), k = Math.ceil(l/1.5), at = s => { let i = 0; while(i<parts.length-1 && s>parts[i].l) s -= parts[i++].l; return parts[i].at(s); };
    return {l, at, near: p => parts.map(x => x.near(p)).reduce((a,b) => off(p,a)<off(p,b) ? a : b), dots: Array.from({length:k+1},(_,i) => at(l*i/k))}; });
}
function strands(all, count, core){
  const total = all.reduce((a,x)=>a+x.l,0)+core*2, out = new Float32Array(count*16); let n = 0, seed = 7;
  const rnd = () => { seed = (seed*16807)%2147483647; return seed/2147483647; };
  const step = 2.6;
  while(n < count){
    let u = rnd()*total, own = 0; while(own<2 && u>all[own].l){ u-=all[own].l; own++; }
    const line = all[own], at = line.at; let p, nn, tang, c;
    const cap = own===2 && u>line.l, s = Math.min(u,line.l);
    const a = at(Math.max(0,s-.4)), b = at(Math.min(line.l,s+.4)), m = at(s), d = unit([b[0]-a[0],b[1]-a[1],0]), side = [-d[1],d[0],0];
    if(cap){ const z = rnd(), f = rnd()*6.2832, h = Math.sqrt(1-z*z); nn = [0,1,2].map(i => d[i]*z + side[i]*h*Math.cos(f) + (i===2)*h*Math.sin(f)); c = [0,0,0]; }
    else { const f = rnd()*6.2832; nn = [side[0]*Math.cos(f), side[1]*Math.cos(f), Math.sin(f)];
      const gs = (Math.round(s/step)+ .7*(Math.sin(Math.round(s/step)*12.9+Math.round(f*core/step)*78.2)*43758.5%1))*step, gf = (Math.round(f*core/step)+.7*(Math.sin(Math.round(s/step)*39.3+Math.round(f*core/step)*11.1)*24634.6%1))*step/core;
      c = [0,1,2].map(i => d[i]*(gs-s) + core*((i<2?side[i]:0)*(Math.cos(gf)-Math.cos(f)) + (i===2)*(Math.sin(gf)-Math.sin(f)))); }
    p = [m[0]+nn[0]*core, m[1]+nn[1]*core, nn[2]*core];
    let near = 1e9, hit = null; all.forEach((o,i) => { if(i===own) return; const q = o.near(p), e = off(p,q); if(e<near){ near=e; hit=q; } });
    if(near+p[2]*p[2] < core*core*.92) continue;  // it would stand within another stroke
    near = Math.sqrt(near+p[2]*p[2]); if(near < core+10){ const k = .5+.5*Math.max(0,Math.min(1,(near-core)/10)); nn = unit([nn[0]*k+(p[0]-hit[0])/near*(1-k), nn[1]*k+(p[1]-hit[1])/near*(1-k), nn[2]*k+p[2]/near*(1-k)]); }
    tang = own===0 ? d.map(x=>-x) : d;
    out.set([...p,...nn,...tang,...c,rnd(),rnd(),rnd(),rnd()], n*16); n++;
  }
  return out;
}
function tubes(all, core){
  const out = []; for(const o of all){ const k = o.dots.length; const ring = i => { const a=o.dots[Math.max(0,i-1)], b=o.dots[Math.min(k-1,i+1)], d=unit([b[0]-a[0],b[1]-a[1]]); return Array.from({length:13},(_,j)=>{const f=j/12*6.2832; return [o.dots[i][0]-d[1]*Math.cos(f)*core, o.dots[i][1]+d[0]*Math.cos(f)*core, Math.sin(f)*core];}); };
    let was = ring(0); for(let i=1;i<k;i++){ const now = ring(i); for(let j=0;j<12;j++) out.push(...was[j],...was[j+1],...now[j],...now[j],...was[j+1],...now[j+1]); was = now; } }
  return new Float32Array(out);
}
function distance(all){
  const dots = all.flatMap(o => o.dots), out = new Float32Array(GRID*GRID*4);
  for(let y=0;y<GRID;y++) for(let x=0;x<GRID;x++){ const X=((x+.5)/GRID-.5)*2*SPAN, Y=((y+.5)/GRID-.5)*2*SPAN; let d=1e9; for(const o of dots) d=Math.min(d,(o[0]-X)**2+(o[1]-Y)**2); out[(y*GRID+x)*4]=Math.sqrt(d); }
  return out;
}
// The same file builds the strands in a worker, so that the page never waits for them
if(typeof document === "undefined") onmessage = ({data: {count, core}}) => { const all = lines(), made = [strands(all,count,core), tubes(all,core), distance(all)]; postMessage(made, made.map(one => one.buffer)); };
export function fur(canvas, o = {}){
  o = {count: 220000, core: 7, len: 12, wide: .2, vivid: 1.12, amb: .55, gloss: .6, size: .86, x: 0, y: 0, tilt: .5, dpr: 2, still: false, ...o};  // still draws one frame alone, the one in which it begins
  const gl = canvas.getContext("webgl2", {antialias:true, alpha:true, premultipliedAlpha:true, powerPreference:"high-performance"}); if(!gl || !gl.getExtension("EXT_color_buffer_float") && !gl.getExtension("OES_texture_float_linear") && !gl.getExtension("EXT_color_buffer_half_float")) return null;
  const card = gl.getExtension("WEBGL_debug_renderer_info"); if(/swiftshader|llvmpipe|softpipe|software|basic render/i.test(gl.getParameter(card ? card.UNMASKED_RENDERER_WEBGL : gl.RENDERER))) return null;  // with no graphics card it would draw 5 frames a second and hold up each other page
  const make = (v,f) => { const P = gl.createProgram(); for(const [k,s] of [[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){ const S = gl.createShader(k); gl.shaderSource(S,s); gl.compileShader(S); if(!gl.getShaderParameter(S,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(S)); gl.attachShader(P,S); } gl.linkProgram(P); if(!gl.getProgramParameter(P,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(P)); const u = {}; return {P, u: k => u[k] ??= gl.getUniformLocation(P,k)}; };
  const hair = make(VS,FS), body = make(TV,TF), D = 620, still = o.still, soft = 190;
  const key = unit([-.5,.75,.62]), rim = unit([.8,.25,-.55]), inks = Object.fromEntries(["root","mid","tip","tip2","sheen","band"].map(k => [k,hex(o[k])]));
  const see = {yaw:0, pitch:0, px:0, py:0, hand:null, was:null, shake:0, blow:0}, bend = new Float32Array(GRID*GRID*4), speed = new Float32Array(GRID*GRID*2);
  let view, R = [1,0,0,0,1,0,0,0,1], awake = 0, time = 3, last = 0, busy = false, seen = true, hairs, tube, corners, share = 1, dpr = o.dpr, slow = 0, calm = 0, before = scrollY;
  const buffer = (data, program, parts) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER,data,gl.STATIC_DRAW);
    for(const [k,s,f] of parts){ const a = gl.getAttribLocation(program,k); if(a<0) continue; gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a,s,gl.FLOAT,false,parts.length>1?64:0,f*4); if(parts.length>1) gl.vertexAttribDivisor(a,1); } return v; };
  const tex = (slot, d) => { const x = gl.createTexture(); gl.activeTexture(gl.TEXTURE0+slot); gl.bindTexture(gl.TEXTURE_2D,x); gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA16F,GRID,GRID,0,gl.RGBA,gl.FLOAT,d); for(const k of [gl.TEXTURE_MIN_FILTER,gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D,k,gl.LINEAR); for(const k of [gl.TEXTURE_WRAP_S,gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D,k,gl.CLAMP_TO_EDGE); };
  const size = () => { const r = Math.min(devicePixelRatio||1,dpr), w = canvas.clientWidth, h = canvas.clientHeight, W = Math.round(w*r), H = Math.round(h*r); if(canvas.width!==W||canvas.height!==H){ canvas.width=W; canvas.height=H; } gl.viewport(0,0,W,H); const fy = D*o.size/115*Math.min(1,w/h); view = [fy*h/w,fy,D,o.x]; };
  const ray = (cx,cy) => { const b = canvas.getBoundingClientRect(), X = ((cx-b.left)/b.width*2-1-o.x)/view[0], Y = (1-(cy-b.top)/b.height*2-o.y)/view[1], turn = v => [0,1,2].map(i => R[i*3]*v[0]+R[i*3+1]*v[1]+R[i*3+2]*v[2]), a = turn([0,0,D]), d = turn([X,Y,-1]), k = (9-a[2])/d[2]; return [a[0]+d[0]*k, a[1]+d[1]*k]; };
  const stroke = dt => { const h = see.hand, w = see.was; see.was = h; let hx = 0, hy = 0; if(h&&w){ hx = h[0]-w[0]; hy = h[1]-w[1]; const l = Math.hypot(hx,hy); if(l>30){ hx*=30/l; hy*=30/l; } }
    const on = hx||hy, blow = see.blow; see.blow = 0; if(on||blow) calm = 0; else if((calm+=dt)>4) return;
    for(let i=0;i<GRID*GRID;i++){ let bx=bend[i*4], by=bend[i*4+1], vx=speed[i*2], vy=speed[i*2+1]+blow; if(on){ const X=((i%GRID+.5)/GRID-.5)*2*SPAN, Y=(((i/GRID|0)+.5)/GRID-.5)*2*SPAN, dx=w[0]-h[0], dy=w[1]-h[1], ll=dx*dx+dy*dy||1, k=Math.max(0,Math.min(1,((X-h[0])*dx+(Y-h[1])*dy)/ll)), d=(X-h[0]-dx*k)**2+(Y-h[1]-dy*k)**2; if(d<soft*5){ const f=Math.exp(-d/soft); vx+=hx*f*1.3; vy+=hy*f*1.3; } }
      vx+=(-26*bx-5.2*vx)*dt; vy+=(-26*by-5.2*vy)*dt; bx+=vx*dt; by+=vy*dt; const l=Math.hypot(bx,by); if(l>1.7){ bx*=1.7/l; by*=1.7/l; } bend[i*4]=bx; bend[i*4+1]=by; speed[i*2]=vx; speed[i*2+1]=vy; }
    gl.activeTexture(gl.TEXTURE0); gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,GRID,GRID,gl.RGBA,gl.FLOAT,bend); };
  const paint = dt => { size(); stroke(dt); see.shake *= Math.exp(-dt*3.2); if(see.shake<.01) see.shake = 0;
    const ty = Math.sin(time*.42)*o.tilt+see.px*.28, tx = Math.sin(time*.31+1)*.16+see.py*.18, k = (1-Math.exp(-dt*3))*awake, dy = (ty-see.yaw)*k, dx = (tx-see.pitch)*k; see.yaw += dy; see.pitch += dx;
    const y = see.yaw+see.shake*Math.sin(time*38)*.16, x = see.pitch, cy=Math.cos(y), sy=Math.sin(y), cx=Math.cos(x), sx=Math.sin(x);
    R = [cy, sx*sy, -cx*sy, 0, cx, sx, sy, -sx*cy, cx*cy]; awake = Math.min(1,awake+dt/1.5); canvas.parentElement.style.setProperty("--turn",cy.toFixed(3));
    gl.clearColor(0,0,0,0); gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
    const B = body.u; gl.useProgram(body.P); gl.uniformMatrix3fv(B("R"),false,R); gl.uniform4fv(B("view"),view); gl.uniform3fv(B("root"),inks.root); gl.uniform1f(B("high"),o.y); gl.bindVertexArray(tube); gl.drawArrays(gl.TRIANGLES,0,corners);
    const U = hair.u; gl.useProgram(hair.P); gl.uniformMatrix3fv(U("R"),false,R); gl.uniform4fv(U("view"),view); gl.uniform3fv(U("key"),key); gl.uniform3fv(U("rim"),rim); gl.uniform3fv(U("spin"),[dx/Math.max(dt,.008),dy/Math.max(dt,.008),0]); gl.uniform1i(U("brush"),0); gl.uniform1i(U("field"),1);
    for(const [k,v] of Object.entries({time, high:o.y, len:o.len, wide:o.wide/Math.sqrt(share), px:2/(canvas.height*view[1]), shake:see.shake, amb:o.amb, gloss:o.gloss, vivid:o.vivid})) gl.uniform1f(U(k),v);
    for(const k in inks) gl.uniform3fv(U(k),inks[k]);
    gl.bindVertexArray(hairs); gl.drawArraysInstanced(gl.TRIANGLE_STRIP,0,(SEG+1)*2,Math.round(o.count*share)); canvas.frames = (canvas.frames||0)+1; };
  // A machine that cannot hold 40 frames in a second gets fewer points, then fewer and wider strands
  const ease = dt => { slow = dt>.025 ? slow+1 : Math.max(0,slow-2); if(slow>24){ slow = -30; if(dpr>1.25) dpr = Math.max(1.25,dpr-.5); else if(share>.3) share *= .6; } };
  const loop = ms => { busy = false; if(!seen||document.hidden) return last = 0; const dt = last ? Math.min(.033,(ms-last)/1000) : .016; if(last) ease((ms-last)/1000); last = ms; time += dt; paint(dt); go(); };
  const go = () => { if(!busy&&hairs&&!still){ busy = true; requestAnimationFrame(loop); } };
  const worker = new Worker(new URL(import.meta.url),{type:"module"}); worker.postMessage({count:o.count, core:o.core});
  worker.onmessage = ({data: [hair_, tube_, far]}) => { worker.terminate(); hairs = buffer(hair_,hair.P,[["p",3,0],["n",3,3],["g",3,6],["c",3,9],["r",4,12]]); tube = buffer(tube_,body.P,[["p",3,0]]); corners = tube_.length/3; tex(1,far); tex(0,bend); gl.enable(gl.DEPTH_TEST); paint(.016); canvas.parentElement.classList.add("grown"); go(); };
  if(!still){
    addEventListener("pointermove", e => { if(!view||!seen) return; const b = canvas.getBoundingClientRect(); see.px = ((e.clientX-b.left)/b.width-.5-o.x/2)*2; see.py = ((e.clientY-b.top)/b.height-.5)*2; see.hand = ray(e.clientX,e.clientY); }, {passive:true});
    addEventListener("scroll", () => { see.blow += Math.max(-3,Math.min(3,(scrollY-before)*.045)); before = scrollY; }, {passive:true}); canvas.addEventListener("pointerdown", () => see.shake = 1);
  }
  new IntersectionObserver(e => { seen = e.at(-1).isIntersecting; go(); }).observe(canvas); document.addEventListener("visibilitychange",go);
  return {see, options:o, inks: to => { for(const k in to) if(k in inks) inks[k] = hex(to[k]); }};
}
