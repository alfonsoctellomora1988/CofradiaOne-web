/* Contrato v1 propuesto; no activar publicación hasta validar con Panel. */
(async function(){
 const root=document.getElementById('catalogo-planes'), status=document.getElementById('catalogo-estado');
 if(!root||!status)return;
 const controller=new AbortController();
 const timeout=setTimeout(()=>controller.abort(),8000);
 function valid(p){return p&&typeof p.nombre==='string'&&p.nombre.trim()&&typeof p.descripcion==='string'&&Number.isSafeInteger(p.precio_centimos)&&p.precio_centimos>=0&&p.moneda==='EUR'&&['mes','año'].includes(p.periodicidad)&&typeof p.impuestos==='string'&&p.impuestos.trim();}
 function node(tag,value){const n=document.createElement(tag);n.textContent=value;return n;}
 try{
 const response=await fetch('/api/v1/catalogo-comercial',{signal:controller.signal,credentials:'omit',cache:'no-cache',headers:{Accept:'application/json'}});
 if(!response.ok)throw Error('HTTP');
 const data=await response.json();
 if(data.version!==1||!Array.isArray(data.planes)||data.planes.length>100||!data.planes.every(valid))throw Error('Contrato');
 const fragment=document.createDocumentFragment();
 for(const p of data.planes){
 const card=document.createElement('article');
 card.append(node('h3',p.nombre),node('p',p.descripcion));
 const price=node('p',new Intl.NumberFormat('es-ES',{style:'currency',currency:p.moneda}).format(p.precio_centimos/100)+' / '+p.periodicidad);
 price.className='plan-price';
 card.append(price,node('p',p.impuestos));
 fragment.append(card);
 }
 root.replaceChildren(fragment);
 status.textContent=data.planes.length?'':'No hay planes publicados en este momento.';
 }catch(e){root.replaceChildren();status.textContent='El catálogo comercial no está disponible en este momento.';}
 finally{clearTimeout(timeout);}
})();
