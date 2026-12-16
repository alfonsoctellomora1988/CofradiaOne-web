const menu=document.querySelector('.menu');
const links=document.querySelector('#links');
const mobile=window.matchMedia('(max-width: 1099px)');
function closeMenu(){links.classList.remove('open');menu.setAttribute('aria-expanded','false');}
menu.addEventListener('click',()=>{const open=links.classList.toggle('open');menu.setAttribute('aria-expanded',String(open));});
links.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu();});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&links.classList.contains('open')){closeMenu();menu.focus();}});
document.addEventListener('click',e=>{if(!e.target.closest('.nav'))closeMenu();});
mobile.addEventListener('change',closeMenu);

// La maqueta no debe transmitir información, ni siquiera mediante envío implícito.
document.querySelector('#demo-form')?.addEventListener('submit',e=>e.preventDefault());
