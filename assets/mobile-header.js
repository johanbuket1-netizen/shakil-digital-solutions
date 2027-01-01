/* mobile-header-compact: one-row header, nav behind Menu toggle (<=900px) */
;(function(){
if(document.getElementById('mobile-header-compact-v1'))return;
var css='@media(max-width:900px){'
+'header.sd-compact{position:sticky!important;top:0!important;z-index:1000!important}'
+'header.sd-compact .nav,header.sd-compact>.container{flex-wrap:nowrap!important;gap:10px!important;align-items:center!important;padding-top:8px!important;padding-bottom:8px!important}'
+'header.sd-compact.clean-header{display:flex!important;flex-wrap:nowrap!important;gap:10px!important;align-items:center!important;padding:8px 16px!important}'
+'header.sd-compact .brand{flex:0 1 auto!important;min-width:0!important;gap:8px!important}'
+'header.sd-compact .brand img{width:38px!important;height:38px!important}'
+'header.sd-compact .brand-text{font-size:.95rem!important;white-space:nowrap!important}'
+'header.sd-compact .brand small,header.sd-compact .brand-text small,header.sd-compact .brand span{display:none!important}'
+'header.sd-compact .brand b{font-size:.95rem!important;white-space:nowrap!important}'
+'header.sd-compact nav,header.sd-compact .navlinks,header.sd-compact .nav-links{display:none!important;position:absolute!important;top:100%!important;left:0!important;right:0!important;width:auto!important;flex-direction:column!important;flex-wrap:nowrap!important;align-items:stretch!important;gap:0!important;background:#0b2a4a!important;padding:8px 20px 14px!important;box-shadow:0 14px 24px rgba(0,0,0,.28)!important;z-index:999!important}'
+'header.sd-compact.sd-menu-open nav,header.sd-compact.sd-menu-open .navlinks,header.sd-compact.sd-menu-open .nav-links{display:flex!important}'
+'header.sd-compact:not(.clean-header)>nav{display:flex!important;position:static!important;flex-direction:row!important;flex-wrap:nowrap!important;align-items:center!important;gap:10px!important;width:auto!important;background:transparent!important;padding-top:8px!important;padding-bottom:8px!important;box-shadow:none!important}'
+'header.sd-compact .navlinks a,header.sd-compact.clean-header nav a{padding:11px 2px!important;border-bottom:1px solid rgba(255,255,255,.14)!important;font-size:1rem!important}'
+'header.sd-compact .cta-wrap{flex:0 0 auto!important;gap:8px!important;margin-left:auto!important}'
+'header.sd-compact .cta-wrap .btn,header.sd-compact .clean-cta,header.sd-compact>nav>.btn{padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important}'
+'header.sd-compact>nav>.btn{margin-left:auto!important}'
+'header.sd-compact .clean-cta{margin-left:auto!important}'
+'header.sd-compact .menu-btn,header.sd-compact .sd-menu-btn,header.sd-compact button{display:inline-flex!important;align-items:center!important;padding:.5rem .75rem!important;font-size:.85rem!important;white-space:nowrap!important}'
+'}'
+'@media(max-width:520px){header.sd-compact .brand-text,header.sd-compact .brand b{display:none!important}}';
var st=document.createElement('style');st.id='mobile-header-compact-v1';st.textContent=css;(document.head||document.documentElement).appendChild(st);
function init(){
var h=document.querySelector('header');if(!h)return;
h.classList.add('sd-compact');
var nav=h.querySelector('.navlinks,.nav-links')||h.querySelector('nav');
var btn=null;
h.querySelectorAll('button').forEach(function(b){if(!btn&&/menu|close/i.test(b.textContent))btn=b;});
if(!btn)btn=h.querySelector('.menu-btn,.hamburger,.nav-toggle');
if(!btn&&nav){btn=document.createElement('button');btn.type='button';btn.className='menu-btn sd-menu-btn';btn.textContent='Menu';h.appendChild(btn);}
if(!btn||btn.dataset.sdMenu)return;
btn.dataset.sdMenu='1';btn.removeAttribute('onclick');btn.onclick=null;
btn.setAttribute('aria-expanded','false');
if(nav&&!nav.id)nav.id='sd-mobile-nav';
if(nav)btn.setAttribute('aria-controls',nav.id);
btn.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var open=h.classList.toggle('sd-menu-open');btn.setAttribute('aria-expanded',open?'true':'false');btn.textContent=open?'Close':'Menu';});
if(nav)nav.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){h.classList.remove('sd-menu-open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';});});
document.addEventListener('keydown',function(e){if(e.key==='Escape'){h.classList.remove('sd-menu-open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';}});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
[300,1000,2500,5000].forEach(function(ms){setTimeout(init,ms);});
})();
/* mobile-header-compact-v3: remove duplicate created Menu, restore brand name, lang tabs into dropdown */
;(function(){
var css='@media(max-width:900px){'
+'header.sd-compact:not(.clean-header)>.sd-menu-btn{display:none!important}'
+'header.sd-compact .brand>span{display:block!important}'
+'header.sd-compact .brand>span>span{display:none!important}'
+'header.sd-compact .navlinks .lang-tabs{margin-top:10px!important;width:auto!important}'
+'}'
+'@media(max-width:520px){header.sd-compact .brand>span{display:none!important}}';
var st=document.createElement('style');st.id='mobile-header-compact-v3';st.textContent=css;(document.head||document.documentElement).appendChild(st);
function fix(){
var h=document.querySelector('header');if(!h)return;
h.classList.add('sd-compact');
var nav=h.querySelector('.navlinks,.nav-links');
var lt=h.querySelector('.lang-tabs');
if(lt&&nav&&lt.parentNode!==nav)nav.appendChild(lt);
var btns=[];h.querySelectorAll('button').forEach(function(b){if(/menu|close/i.test(b.textContent))btns.push(b);});
var original=null;btns.forEach(function(b){if(!original&&!b.classList.contains('sd-menu-btn'))original=b;});
if(original)btns.forEach(function(b){if(b.classList.contains('sd-menu-btn'))b.remove();});
var btn=original||btns[0];
if(!btn||btn.dataset.sdMenu)return;
btn.dataset.sdMenu='1';btn.removeAttribute('onclick');btn.onclick=null;
btn.setAttribute('aria-expanded',h.classList.contains('sd-menu-open')?'true':'false');
if(nav&&!nav.id)nav.id='sd-mobile-nav';
if(nav)btn.setAttribute('aria-controls',nav.id);
btn.addEventListener('click',function(e){e.preventDefault();e.stopPropagation();var open=h.classList.toggle('sd-menu-open');btn.setAttribute('aria-expanded',open?'true':'false');btn.textContent=open?'Close':'Menu';});
if(nav)nav.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){h.classList.remove('sd-menu-open');btn.setAttribute('aria-expanded','false');btn.textContent='Menu';});});
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',fix);else fix();
[300,800,1500,3000,6000,10000].forEach(function(ms){setTimeout(fix,ms);});
})();
