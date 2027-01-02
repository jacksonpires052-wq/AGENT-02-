// cor de cinema: entra no fim de cada desenho, na placa de video, sem passada extra. Usado no mapa e nos passeios por dentro
self.COR=(()=>{
// sombra (r,g,b), contraste, luz (r,g,b), saturacao, preto lavado
const L=[['Frio',[-.026,.000,.050,.34, -.030,.010,.050,.90, 0]]];
let pausa=false; const n=0; // so o Frio, pedido do Jackson em 02/01/2027. Sem botao: nao ha o que escolher
const F=`
uniform vec4 gcS,gcH;uniform vec2 gcX;
void main(){main_cor();if(gcX.x>0.){vec3 c=gl_FragColor.rgb;float l=dot(c,vec3(.299,.587,.114));c=mix(vec3(l),c,gcH.a);vec3 k=clamp(c,0.,1.);c=mix(c,k*k*(3.-2.*k),gcS.a);l=clamp(dot(c,vec3(.299,.587,.114)),0.,1.);float w=smoothstep(.06,.86,l);c+=gcS.rgb*(1.-w)*smoothstep(0.,.10,l)+gcH.rgb*w*(1.-.55*l*l);c=c*(1.-gcX.y)+gcX.y;gl_FragColor.rgb=clamp(c,0.,1.);}}`;
const liga=ren=>{const gl=ren.getContext(),src=gl.shaderSource.bind(gl),usa=gl.useProgram.bind(gl),P=new WeakMap();
 gl.shaderSource=(s,t)=>src(s,gl.getShaderParameter(s,gl.SHADER_TYPE)===gl.FRAGMENT_SHADER&&/gl_FragColor/.test(t)&&/void\s+main\s*\(/.test(t)?t.replace(/void\s+main\s*\(\s*(void)?\s*\)/,'void main_cor()')+F:t);
 gl.useProgram=p=>{usa(p);if(!p)return;let u=P.get(p);if(u===undefined){const x=gl.getUniformLocation(p,'gcX');u=x?[x,gl.getUniformLocation(p,'gcS'),gl.getUniformLocation(p,'gcH')]:null;P.set(p,u);}if(!u)return;const a=pausa?null:L[n][1];if(!a){gl.uniform2f(u[0],0,0);return;}gl.uniform2f(u[0],1,a[8]);gl.uniform4f(u[1],a[0],a[1],a[2],a[3]);gl.uniform4f(u[2],a[4],a[5],a[6],a[7]);};};
const botao=()=>{};
return {liga,botao,pausa:v=>{pausa=v;},get n(){return n}};
})();
