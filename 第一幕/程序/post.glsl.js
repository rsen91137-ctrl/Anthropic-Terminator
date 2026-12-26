// final compositor. A = current / outgoing picture, B = incoming picture, TX = 2D text layer
window.POST=`#version 300 es
precision highp float;out vec4 o;uniform vec2 R;uniform float F;uniform sampler2D A,B,TX;
uniform float sA,sB,rA,rB,ca,shx,shy,expo,sat;            // scale, radial blur, rgb split, shake, exposure, saturation
uniform float ring,rewind,scan,seam,redfill,fade,vig,grain,dirt,boom,desatA,spark,eyeon;
uniform vec2 cA,cB,AP,off;                                    // off = vertical offset of left / right half (px)
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
#define S(a,b,x) smoothstep(a,b,x)
vec2 mir(vec2 u){u=abs(u);return min(u,2.-u);}
vec3 smp(sampler2D t,vec2 uv,float sc,float rad,vec2 c,float split){
  vec2 q=(uv-c)/sc+c;if(rad<.001&&split<.00001)return texture(t,mir(q)).rgb;
  vec3 s=vec3(0.);float n=0.;int N=rad>.001?20:1;float j=h21(uv*R+F)-.5;
  for(int i=0;i<N;i++){float k=1.-rad*((float(i)+j*step(1.5,float(N)))/float(N));vec2 u=(q-c)*k+c;vec2 d=vec2(split,0.)+(q-c)*rad*.035;
   s+=vec3(texture(t,mir(u+d)).r,texture(t,mir(u)).g,texture(t,mir(u-d)).b);n+=1.;}
  return s/n;}
vec3 grade(vec3 c,float s){float l=dot(c,vec3(.2126,.7152,.0722));return mix(vec3(l),c,s);}
void main(){vec2 uv=gl_FragCoord.xy/R;vec2 asp=vec2(R.x/R.y,1.);vec2 u=uv+vec2(shx,-shy)/vec2(1920.,1080.);
  vec2 rp=(uv-AP)*asp;float rl=length(rp);vec3 c;
  float band=0.;if(rewind>0.){float l=floor(uv.y*270.);float by=fract(uv.y*1.3+F*.137);band=S(.10,.0,abs(by-.5))*.9+S(.035,.0,abs(fract(uv.y*.9-F*.211)-.35));
    u.x+=rewind*((h21(vec2(l,F))-.5)*.010*(1.+7.*band)+.018*band*sin(uv.y*60.+F));u.y+=rewind*(h21(vec2(F,3.))-.5)*.012;}
  c=smp(A,u,sA,rA,cA,ca);if(desatA>0.)c=grade(c,1.-desatA);
  // shock wave opening from AP, incoming picture inside
  if(ring>0.){float r=ring;float w=.045+.03*r;vec2 nn=rp/(rl+1e-4);float d=rl-r-.020*(n2(nn*3.+F*.4)-.5)*min(1.,r*2.);vec2 dir=rp/(rl+1e-4)/asp;
    float push=exp(-pow((rl-r-.09)/.13,2.))*.075;vec3 oa=smp(A,u-dir*push,sA,rA,cA,.004+ca);float pin=exp(-pow((rl-r+.07)/.12,2.))*.05;vec3 ib=smp(B,u+dir*pin,sB,rB,cB,.003+ca);
    c=mix(ib,oa,S(-.006,.006,d));float e=exp(-pow(d/(w*.45),2.));c+=vec3(1.,.55,.20)*e*1.25+vec3(1.,.92,.78)*exp(-pow(d/(w*.13),2.))*1.1;c+=vec3(1.,.40,.10)*exp(-max(0.,d)*9.)*step(0.,d)*.30*S(2.2,.2,r);}
  // scan line, top to bottom, incoming picture above it
  if(scan>0.){float y=1.-uv.y;float d=y-scan;vec3 b=smp(B,u,sB,rB,cB,ca+.0015*exp(-abs(d)*30.));c=d<0.?b:c;c+=vec3(1.,.16,.07)*exp(-abs(d)*(d<0.?26.:60.))*.85+vec3(1.,.85,.75)*S(.0032,.0010,abs(d))*1.2;}
  // one face, two halves: left = B, right = A, slammed together on the centre line
  if(seam>0.){float e=(uv.x-.5)*1920.;vec2 ul=u-vec2(0.,off.x/1080.),ur=u;float cov=step(0.,ul.y);vec3 L=smp(B,ul,sB,rB,cB,ca),Q=smp(A,ur,sA,rA,cA,ca),un=Q;
    float mv=min(1.,abs(off.x)/200.);if(mv>0.){vec3 l2=L;for(int i=1;i<9;i++)l2+=smp(B,ul+vec2(0.,.09*mv*float(i)/9.),sB,0.,cB,ca);L=l2/9.;}L=mix(un,L,cov);float sm=mix(1.,cov,step(1.,off.x));
    c=e<0.?L:Q;float j=(n2(vec2(uv.y*26.,F*1.7))-.5)*9.+(n2(vec2(uv.y*90.,F*2.9))-.5)*5.;float d=abs(e+j*.55);float g=seam;
    c+=g*sm*(vec3(1.,.80,.72)*S(2.6,.6,d)+vec3(1.,.13,.05)*exp(-d*.13)*1.15+vec3(1.,.09,.03)*exp(-abs(e)*.012)*.30);}
  // sparks thrown out of the seam when the halves meet
  if(spark>0.){float t=spark;for(int i=0;i<64;i++){float fi=float(i);float sd=h21(vec2(fi,1.));float dirx=sd>.5?1.:-1.;vec2 v=vec2(dirx*(.35+2.4*h21(vec2(fi,2.))),(h21(vec2(fi,3.))-.35)*2.2);float y0=(h21(vec2(fi,4.))-.5)*.72;
      vec2 p=vec2((uv.x-.5)*asp.x,uv.y-.5-y0);vec2 q=vec2(v.x*t,v.y*t-1.9*t*t),vv=normalize(vec2(v.x,v.y-3.8*t));vec2 dq=p-q;float a=dot(dq,vv),b=abs(dot(dq,vec2(-vv.y,vv.x)));
      float len=.012+.030*h21(vec2(fi,5.));c+=mix(vec3(1.,.42,.12),vec3(1.,.90,.70),h21(vec2(fi,6.)))*S(.0022,.0006,b)*S(len,0.,abs(a))*S(.42,.05,t)*1.5;}}
  // debris + dust on the crush
  if(dirt>=0.){vec3 dc=vec3(0.);float al=0.;float t=dirt;vec2 o0=vec2(-.10,-.16);
    for(int i=0;i<90;i++){float fi=float(i);float an=h21(vec2(fi,1.))*3.6-.25;float sp=.55+2.3*h21(vec2(fi,2.));float near=step(.86,h21(vec2(fi,5.)));float w=.0011+.0046*pow(h21(vec2(fi,3.)),3.)+near*t*.012;vec2 v=vec2(cos(an),sin(an))*sp;vec2 p=rp-o0-(vec2(h21(vec2(fi,9.)),h21(vec2(fi,10.)))-.5)*vec2(.34,.13)-vec2(v.x*t,v.y*t-2.1*t*t);
      vec2 vv=vec2(v.x,v.y-4.2*t);float vl=length(vv);vv/=vl;float L=vl*.0075*(.35+.9*h21(vec2(fi,11.)))+w*.8;float a0=dot(p,vv),b0=dot(p,vec2(-vv.y,vv.x));float d=length(vec2(max(abs(a0)-L,0.),b0));      // a chip, smeared along its path like a 1/48 s shutter
      float a=S(w*1.35+.0012,w*.35,d)*S(1.05,.55,t)*S(-.03,.10,t+.02)*(.40+.60*h21(vec2(fi,8.)))*(1.-near*.45);dc=mix(dc,mix(vec3(.05,.08,.20),vec3(.50,.62,.92),pow(h21(vec2(fi,6.)),1.6)),step(al,a));al=max(al,a);}
    c=mix(c,dc,al*.85);}
  if(rewind>0.){c=mix(c,grade(c,.45)*vec3(.92,1.02,1.12),rewind*.6);c+=rewind*band*(h21(vec2(floor(uv.x*420.),floor(uv.y*270.)+F))-.35)*.65;c*=1.-rewind*.16*step(.5,fract(uv.y*270.));}
  if(boom>0.)c+=vec3(1.,.45,.15)*exp(-rl*1.5)*boom;
  if(eyeon>0.)c+=(vec3(1.,.05,.02)*exp(-rl*9.)*.9+vec3(1.,.04,.02)*exp(-abs(rp.y)*70.)*exp(-abs(rp.x)*2.2)*.8+vec3(1.,.6,.5)*exp(-rl*60.))*eyeon;
  if(redfill>0.){float r=S(redfill*2.4,redfill*2.4-.9,rl);c=mix(c,vec3(.36,.012,.006)*(1.25-.45*rl),clamp(r*1.15,0.,1.)*S(0.,.12,redfill));}
  c=grade(c,sat)*exp2(expo);
  vec4 tx=texture(TX,vec2(uv.x,1.-uv.y)+vec2(shx,shy)*.35/vec2(1920.,1080.));
  c=mix(c,c*(1.-.55*dot((uv-.5)*vec2(1.25,1.05),(uv-.5)*vec2(1.25,1.05))*2.),vig);
  c+=(h21(uv*R+vec2(F*7.,F*3.))-.5)*grain;c*=fade;{vec3 h=max(vec3(0.),c-.92);c=min(c,vec3(.92))+.08*(1.-exp(-h/.08));}
  c=mix(max(c,0.),tx.rgb/max(tx.a,1e-4),tx.a);o=vec4(c,1);}`;
