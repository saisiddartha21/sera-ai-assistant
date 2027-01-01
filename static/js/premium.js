/* SERA premium layer v4.6: Three.js hero + GSAP ScrollTrigger + micro-interactions.
   Vendored locally (CSP script-src 'self'). All guarded: failures never break chat. */
(function(){
"use strict";
var reduced=window.matchMedia&&window.matchMedia("(prefers-reduced-motion: reduce)").matches;

/* 7 Micro-interactions: ripple press feedback + copy success state */
document.addEventListener("click",function(e){
  var b=e.target.closest&&e.target.closest("button,.cards article,.chips button");
  if(b&&!reduced){b.classList.add("ripple");var r=b.getBoundingClientRect(),ink=document.createElement("span");
    ink.className="ripple-ink";var d=Math.max(r.width,r.height);
    ink.style.width=ink.style.height=d+"px";ink.style.left=(e.clientX-r.left-d/2)+"px";ink.style.top=(e.clientY-r.top-d/2)+"px";
    b.appendChild(ink);setTimeout(function(){ink.remove()},600);}
  var c=e.target.closest&&e.target.closest(".copy,.copycode");
  if(c){var old=c.textContent;setTimeout(function(){if(/copied/i.test(c.textContent)){c.classList.add("success");
    setTimeout(function(){c.classList.remove("success")},1600);}},60);}
},true);

/* 6 GSAP + ScrollTrigger: hero entrance + section/card reveal on scroll */
try{
  if(window.gsap&&!reduced){
    document.documentElement.classList.add("gsap-on");
    if(window.ScrollTrigger)gsap.registerPlugin(ScrollTrigger);
    gsap.from(".hero h1,.hero p,.hero .prompt,.hero .chips",{y:24,opacity:0,duration:.8,stagger:.1,ease:"power3.out",clearProps:"all"});
    document.querySelectorAll(".section,.cards article,.recent-item").forEach(function(el){
      el.classList.add("reveal");
      if(window.ScrollTrigger){gsap.to(el,{opacity:1,y:0,duration:.7,ease:"power3.out",
        scrollTrigger:{trigger:el,start:"top 92%",once:true}});}
      else{gsap.to(el,{opacity:1,y:0,duration:.7});}
    });
    /* Safety: never leave content hidden */
    setTimeout(function(){document.querySelectorAll(".reveal").forEach(function(el){el.style.opacity=1;el.style.transform="none";});},3500);
  }
}catch(err){document.documentElement.classList.remove("gsap-on");}

/* 5 Three.js hero: subtle floating lavender wireframe shapes, mouse parallax */
try{
  var hero=document.querySelector(".hero");
  if(hero&&window.THREE&&!reduced){
    var canvas=document.createElement("canvas");canvas.id="hero3d";canvas.setAttribute("aria-hidden","true");
    hero.insertBefore(canvas,hero.firstChild);
    var renderer=new THREE.WebGLRenderer({canvas:canvas,alpha:true,antialias:true});
    renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));
    var scene=new THREE.Scene();
    var camera=new THREE.PerspectiveCamera(45,2,.1,100);camera.position.z=9;
    var mat=new THREE.MeshBasicMaterial({color:0x5146e5,wireframe:true,transparent:true,opacity:.32});
    var mat2=new THREE.MeshBasicMaterial({color:0x9b7bff,wireframe:true,transparent:true,opacity:.22});
    var shapes=[];
    [[new THREE.IcosahedronGeometry(1.5,0),mat,3.4,.6],[new THREE.TorusGeometry(1,.32,10,28),mat2,4.6,-1.2],
     [new THREE.OctahedronGeometry(.8,0),mat2,-4.2,1.1],[new THREE.IcosahedronGeometry(.55,0),mat,-3.4,-1.3]
    ].forEach(function(s){var m=new THREE.Mesh(s[0],s[1]);m.position.set(s[2],s[3],0);scene.add(m);shapes.push(m);});
    var mx=0,my=0,running=true;
    hero.addEventListener("pointermove",function(e){var r=hero.getBoundingClientRect();
      mx=((e.clientX-r.left)/r.width-.5)*2;my=((e.clientY-r.top)/r.height-.5)*2;});
    function size(){var w=hero.clientWidth,h=hero.clientHeight;if(w&&h){renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();}}
    size();window.addEventListener("resize",size);
    document.addEventListener("visibilitychange",function(){running=!document.hidden;if(running)requestAnimationFrame(tick);});
    var t0=performance.now();
    function tick(now){if(!running)return;var t=(now-t0)/1000;
      shapes.forEach(function(m,i){m.rotation.x=t*(.18+i*.05);m.rotation.y=t*(.24+i*.04);
        m.position.y+=Math.sin(t*1.2+i*1.7)*.0016;});
      camera.position.x+=(mx*.7-camera.position.x)*.04;
      camera.position.y+=(-my*.45-camera.position.y)*.04;camera.lookAt(0,0,0);
      renderer.render(scene,camera);requestAnimationFrame(tick);}
    requestAnimationFrame(tick);
    window.__seraPremium={three:true,gsap:!!window.gsap};
  }
}catch(err){/* hero stays clean without 3D */}
})();
