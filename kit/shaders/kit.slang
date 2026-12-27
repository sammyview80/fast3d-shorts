import vork;
// ENV studio backdrop, FLOOR floor that melts into it, FLESH wet tissue, ROUGH dry matte surface, WOOD, LIQUID thin clear skin, PARTICLE flying bits. Lengths in units (1 = 10 cm).
struct Inputs {
#if defined(ENV) || defined(DOME)
  float neutral = 0.; float3 view = float3(0,0,-1), teal = float3(.018,.29,.40), glowc = float3(.96,1.,1.); float halo = 1., k = 1.;
#endif
#ifdef FLOOR
  float3 c0 = float3(.05,.36,.44); float r0 = 1.5, r1 = 5., rough = .35;
#endif
#ifdef FLESH
  float3 c0 = float3(.90,.33,.28), c1 = float3(.74,.18,.18); float glow = 0., scale = 9., bump = .5, rough = .34, coat = 1., veins = .55;
#endif
#ifdef ROUGH
  float3 c0 = float3(.7,.6,.45), c1 = float3(.5,.4,.3); float scale = 8., bump = .5, sheen = .3, glow = 0., soft = 0.;
#endif
#ifdef WOOD
  float3 c0 = float3(.70,.55,.39), c1 = float3(.50,.35,.22); float scale = 1.;
#endif
#ifdef LIQUID
  float3 tint = float3(.75,.93,.95); float body = .012, edge = .55;
#endif
#ifdef PARTICLE
  Attribute<float3> org, vel, rnd; Attribute<float> born, life; float3 c0 = float3(.8,.8,.8); float gravity = -9.8, drag = 0., wobble = 0., wet = 0., glow = 0., alpha = 1., soft = 0.;
#endif
}
float h3(int3 p){ uint n = uint(p.x)*73856093u ^ uint(p.y)*19349663u ^ uint(p.z)*83492791u; n = (n^(n>>13))*1274126177u; n ^= n>>16; return float(n & 0xffffffu)/16777215.; }
float noise(float3 p){ float3 f = frac(p); int3 i = int3(floor(p)); f = f*f*f*(f*(f*6.-15.)+10.);
  return lerp(lerp(lerp(h3(i),h3(i+int3(1,0,0)),f.x),lerp(h3(i+int3(0,1,0)),h3(i+int3(1,1,0)),f.x),f.y),lerp(lerp(h3(i+int3(0,0,1)),h3(i+int3(1,0,1)),f.x),lerp(h3(i+int3(0,1,1)),h3(i+int3(1,1,1)),f.x),f.y),f.z); }
float3 rt(float3 p){ return float3(.36*p.x+.48*p.y-.8*p.z,-.8*p.x+.6*p.y,.48*p.x+.64*p.y+.6*p.z); }   // turned octaves hide the noise lattice
float fbm(float3 p){ p = rt(p); float3 q = rt(p*2.03+7.), r = rt(q*2.02+3.); return .5*noise(p)+.27*noise(q)+.15*noise(r)+.08*noise(rt(r*2.03+1.)); }
float2 cells(float3 p){ int3 b = int3(floor(p)); float3 f = frac(p); float a = 9., d = 9.;
  for(int x=-1;x<=1;x++) for(int y=-1;y<=1;y++) for(int z=-1;z<=1;z++){ int3 g = int3(x,y,z); int3 q = b+g; float3 o = float3(g)+float3(h3(q),h3(q+57),h3(q+131))-f; float l = dot(o,o); if(l<a){d=a;a=l;} else if(l<d) d=l; }
  return float2(sqrt(a),sqrt(d)-sqrt(a)); }
#if defined(FLESH) || defined(ROUGH)
float hgt(float3 p){
#ifdef FLESH
  return .62*fbm(p)+.25*smoothstep(0.,.5,cells(p*3.2).y)+.13*noise(p*11.);
#else
  return .55*fbm(p*1.7)+.30*noise(p*7.3)+.15*noise(p*19.);
#endif
}
float3 grad(float3 p){ float e = .02, h = hgt(p); return (float3(hgt(p+float3(e,0,0)),hgt(p+float3(0,e,0)),hgt(p+float3(0,0,e)))-h)/e; }
float3 bumped(ShadingContext c, float3 g, float k){ float3 n = normalize(c.NORMAL); float l = length(g); if(l<1e-6) return n; float3 t = object_direction_to_world(c,g/l)*min(l*k,1.); return normalize(n-(t-n*dot(t,n))); }
#endif
#if defined(ENV) || defined(DOME)
float3 sky(float3 d, Inputs i){
  float3 v = normalize(i.view); float a = acos(clamp(dot(d,v),-1.,1.)); float g = .80*exp(-pow(a/.15,2.))+.22*exp(-pow(a/.34,2.));
  float3 s = i.teal*lerp(.80,1.12,smoothstep(-.7,.7,d.y)); s = lerp(s,dot(s,float3(.2126,.7152,.0722))*float3(1.12,1.,.94),i.neutral); return lerp(s,i.glowc,saturate(g*i.halo)); }
#endif
#ifdef ENV   // lights the objects: nearly neutral, so that things keep their own colours
float3 environment(EnvironmentContext c, Inputs i){
  float3 d = normalize(c.direction), s = sky(d,i); float up = smoothstep(.70,.80,d.y); s += up*float3(1.9,1.95,2.)*smoothstep(.0,.05,abs(d.x-.05));      // two soft boxes above, seen in reflections
  return s*i.k; }
#endif
#ifdef DOME  // what the camera sees behind the objects
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; o.base_color = 0.; o.specular_weight = 0.; o.emission_color = sky(-normalize(c.incoming),i)*i.k; o.emission_luminance = 1.; return blend(o); }
#endif
#ifdef FLOOR
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; o.base_color = i.c0; o.specular_roughness = i.rough; o.specular_weight = .6; o.geometry_opacity = smoothstep(i.r1,i.r0,length(c.rest_position.xz)); return blend(o); }
#endif
#ifdef FLESH
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; float3 p = c.rest_position*i.scale, g = grad(p); float3 a = lerp(i.c1,i.c0,smoothstep(.28,.62,fbm(p*.7))); a *= .90+.22*fbm(p*.45+3.); float vn = pow(1.-abs(2.*noise(p*.33+.8*fbm(p*.5))-1.),18.); a = lerp(a,a*float3(.86,.50,.52),vn*i.veins);
  o.base_color = a; o.subsurface_color = a; o.subsurface_weight = .35; o.subsurface_radius = .06; o.subsurface_radius_scale = float3(1,.35,.25); o.specular_roughness = i.rough; o.geometry_normal = bumped(c,g,.16*i.bump); o.geometry_coat_normal = bumped(c,g,.07*i.bump); o.coat_weight = i.coat; o.coat_roughness = .07; o.coat_ior = 1.42;
  float f = pow(1.-saturate(dot(normalize(c.NORMAL),normalize(c.incoming))),3.); o.emission_color = a+f*.25*float3(1.,.55,.45); o.emission_luminance = i.glow; return blend(o); }
#endif
#ifdef ROUGH
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; float3 p = c.rest_position*i.scale; float m = smoothstep(.30,.65,fbm(p)); float3 a = lerp(i.c0,i.c1,m)*(.92+.16*noise(p*5.)); o.base_color = a; o.subsurface_color = a; o.subsurface_weight = i.soft; o.subsurface_radius = .05; o.geometry_normal = bumped(c,grad(p),.14*i.bump); o.specular_roughness = lerp(.75,.38,i.sheen); o.specular_weight = .35+.5*i.sheen; o.emission_color = a; o.emission_luminance = i.glow; return blend(o); }
#endif
#ifdef WOOD
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; float3 p = c.rest_position*i.scale; float r = fbm(float3(p.x*.5,3.+p.y*3.,p.z*3.2)); float ring = .5+.5*sin(r*46.), por = noise(float3(p.x*7.,5.+p.y*90.,p.z*170.)); float m = saturate(.45*ring+.35*smoothstep(.45,.75,por)+.35*(fbm(p*float3(.5,1.,2.))-.3)); o.base_color = lerp(i.c0,i.c1,m*.75); o.specular_roughness = lerp(.42,.60,m); o.specular_weight = .7; return blend(o); }
#endif
#ifdef LIQUID
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; float f = pow(1.-saturate(abs(dot(normalize(c.NORMAL),normalize(c.incoming)))),2.5); o.base_color = i.tint; o.specular_roughness = .03; o.coat_weight = 1.; o.coat_roughness = .02; o.geometry_opacity = saturate(i.body+i.edge*f); return blend(o); }
#endif
#ifdef PARTICLE
// every bit flies on its own path; it has no size before birth and after death
float3 displace(DisplacementContext c, Inputs i){ float3 o = read_attribute(i.org,c), v = read_attribute(i.vel,c), r = read_attribute(i.rnd,c); float a = c.time-read_attribute(i.born,c), lf = read_attribute(i.life,c); float3 q = c.POSITION-o; float on = (a>=0.&&a<=lf)?1.:0.; a = clamp(a,0.,lf); float s = on*min(1.,a*30.)*saturate((lf-a)*12.); float f = i.drag>0.?(1.-exp(-i.drag*a))/i.drag:a;
  float3 m = o+v*f+float3(0,.5*i.gravity*a*a,0); m += i.wobble*float3(sin(a*(5.+4.*r.x)+r.y*TAU)*r.z,.0,cos(a*(4.+5.*r.z)+r.x*TAU)*r.y)*min(a*2.,1.); return m+q*s-c.POSITION; }
Blend surface(ShadingContext c, Inputs i){ Closure o = {}; float3 r = read_attribute(i.rnd,c).value; o.base_color = i.c0*(.75+.5*r.x); o.specular_ior = 1.4; o.specular_roughness = lerp(.6,.06,i.wet); o.specular_weight = .3+.7*i.wet; o.emission_color = i.c0; o.emission_luminance = i.glow; float e = abs(dot(normalize(c.NORMAL),normalize(c.incoming))); o.geometry_opacity = i.alpha*lerp(1.,e*e*e,i.soft); return blend(o); }
#endif
