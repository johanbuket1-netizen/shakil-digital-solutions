/* mobile-header-fix: single Menu in header row, brand name back, lang tabs in dropdown */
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
var bar=h.querySelector('.nav,.container');
var lt=h.querySelector('.lang-tabs');
if(lt&&nav&&lt.parentNode!==nav)nav.appendChild(lt);
var btns=[];h.querySelectorAll('button').forEach(function(b){if(/menu|close/i.test(b.textContent))btns.push(b);});
var original=null;btns.forEach(function(b){if(!original&&!b.classList.contains('sd-menu-btn'))original=b;});
if(original)btns.forEach(function(b){if(b.classList.contains('sd-menu-btn'))b.remove();});
var btn=original||btns[0];
if(btn&&bar&&btn.parentNode!==bar)bar.appendChild(btn);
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
