(() => {
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const money=n=>`${Number(n||0).toLocaleString('ru-RU')} ₸`;
  const csrf=()=>document.cookie.split('; ').find(x=>x.startsWith('csrftoken='))?.split('=')[1]||'';
  const form=$('#generator-form'), results=$('#results'), preview=$('#menu-preview'), poster=$('#poster-content');
  let latest=[], fullSet=false, cart=window.INITIAL_MENU?.length?window.INITIAL_MENU:JSON.parse(localStorage.getItem('menuCart')||'[]');
  const icons={drink:'☕',bowl:'🥣',burger:'🍔',pizza:'🍕',dessert:'🍰',sushi:'🍣',bakery:'🥐',main:'🍽️'};
  const typeIcon=item=>icons[item.icon]||(/боул|поке/i.test(item.name)?'🥣':/брю|кофе|матча|чай|раф|латте|тоник|лимонад|смузи/i.test(item.name)?'☕':/ризотто|плов|манты/i.test(item.name)?'🍲':/суши|ролл/i.test(item.name)?'🍣':/самса/i.test(item.name)?'🥟':'🍽️');
  const caesar=$('#caesar-story'), caesarStatus=$('#caesar-status');
  let currentStep='concept', scrollFrame=0;
  const plateState={venue:false,vibe:false,category:false,generated:false,design:false,final:false};
  const caesarLabels={empty:'Чистая тарелка',chicken:'Добавляем курицу',romaine:'Свежий ромэн',croutons:'Хрустящие сухарики',parmesan:'Стружка пармезана',dressing:'Финальный соус'};

  function plateReact(kind='tap'){
    if(!caesar)return;
    caesar.classList.remove('plate-react','plate-react-soft');
    void caesar.offsetWidth;
    caesar.classList.add(kind==='soft'?'plate-react-soft':'plate-react');
  }
  function updateCaesar(step=currentStep){
    currentStep=step;
    const state={chicken:plateState.venue,romaine:plateState.vibe||plateState.category,croutons:plateState.generated,parmesan:cart.length>0,dressing:plateState.design};
    Object.entries(state).forEach(([name,visible])=>caesar?.querySelector(`[data-ingredient="${name}"]`)?.classList.toggle('is-visible',visible));
    caesar?.classList.toggle('category-portion',plateState.category);
    caesar?.classList.toggle('is-final',plateState.final);
    const last=['dressing','parmesan','croutons','romaine','chicken'].find(name=>state[name]);
    if(caesarStatus)caesarStatus.textContent=caesarLabels[last||'empty'];
  }
  function updatePlateTurn(){
    scrollFrame=0;
    const progress=window.scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight);
    const turn=Math.sin(window.scrollY/330)*3.2+progress*4;
    caesar?.style.setProperty('--plate-turn',`${turn.toFixed(2)}deg`);
    caesar?.style.setProperty('--plate-progress',progress.toFixed(3));
    caesar?.style.setProperty('--plate-shadow-y',`${(14+progress*16).toFixed(1)}px`);
    caesar?.style.setProperty('--plate-shadow-blur',`${(18+progress*12).toFixed(1)}px`);
    const drift={romaine:-14,chicken:10,croutons:-20,parmesan:17,dressing:-9};
    Object.entries(drift).forEach(([name,amount])=>caesar?.querySelector(`[data-ingredient="${name}"]`)?.style.setProperty('--layer-shift',`${((progress-.5)*amount).toFixed(1)}px`));
  }
  window.addEventListener('scroll',()=>{if(!scrollFrame)scrollFrame=requestAnimationFrame(updatePlateTurn)},{passive:true});
  function refreshCategories(){
    const selected=form.category.value;
    const categories=window.VENUE_CATEGORIES?.[form.venue.value]||[];
    form.category.innerHTML='<option value="" disabled>Выберите категорию</option>'+categories.map(value=>`<option value="${esc(value)}">${esc(value)}</option>`).join('');
    form.category.value=categories.includes(selected)?selected:'';
    plateState.category=Boolean(form.category.value);
    $('#category-hint').textContent=categories.length?`Доступно для этого формата: ${categories.length}`:'Сначала выберите формат заведения.';
  }
  form.venue.addEventListener('change',()=>{plateState.venue=Boolean(form.venue.value);plateState.generated=false;refreshCategories();updateCaesar();plateReact()});
  form.vibe.addEventListener('change',()=>{plateState.vibe=Boolean(form.vibe.value);plateState.generated=false;updateCaesar();plateReact()});
  form.category.addEventListener('change',()=>{plateState.category=Boolean(form.category.value);plateState.generated=false;updateCaesar();plateReact()});
  let promptHasText=Boolean(form.prompt.value.trim());
  form.prompt.addEventListener('input',()=>{
    const hasText=Boolean(form.prompt.value.trim());
    if(hasText&&!promptHasText)$$('input[name="filters"]',form).forEach(input=>{input.checked=false});
    promptHasText=hasText;
  });
  const receipt=document.createElement('div');
  receipt.className='final-session-receipt';
  receipt.setAttribute('aria-hidden','true');
  receipt.innerHTML='<span>MENU MASTER</span><strong>Сессия № 40</strong><p>Дедлайн <b>· вчера</b></p><p>Паника <b>· 0 ₸</b></p><small>ありがとうございます</small>';
  preview.before(receipt);

  function payload(){const fd=new FormData(form), out=Object.fromEntries(fd);out.filters=fd.getAll('filters');out.exclude=JSON.parse(sessionStorage.getItem('shownDishes')||'[]');return out}
  function ingredients(item){return `<table class="economy-table"><thead><tr><th>Продукт</th><th>Количество</th><th>₸</th></tr></thead><tbody>${(item.ingredients||[]).map(x=>`<tr><td>${esc(x.name)}</td><td>${esc(x.amount)}</td><td>${money(x.purchase_price)}</td></tr>`).join('')}</tbody></table>`}
  function card(item,i){const inCart=cart.some(x=>x.name===item.name), margin=Number(item.margin ?? item.analytics?.margin ?? 0);return `<article class="dish-card"><div class="flex justify-between"><small>${esc(item.category)}</small><b>${money(item.price)}</b></div><h3 class="font-serif text-3xl mt-3">${typeIcon(item)} ${esc(item.name)}</h3><p class="mt-2 text-sm text-ink/65">${esc(item.description)}</p><p class="allergens">Аллергены: ${(item.allergens||[]).map(esc).join(', ')||'не указаны'}</p><details class="economy ${margin<60?'low-margin':''}"><summary>Экономика ${margin<60?'⚠️':''}</summary>${ingredients(item)}<p>Себестоимость: ${money(item.food_cost)} · Цена: ${money(item.price)} · Маржа: ${margin}% · Прибыль: ${money(item.analytics?.profit ?? (item.price-item.food_cost))}</p></details><button class="cart-toggle" data-index="${i}">${inCart?'✓ В меню':'+ В меню'}</button></article>`}
  function render(items,warning){latest=items;results.innerHTML=(warning?`<p class="soft-warning">${esc(warning)}</p>`:'')+items.map(card).join('');drawPoster()}
  function drawPoster(){const lang=form.language?.value||'ru',title=lang==='kk'?'МӘЗІР':lang==='en'?'MENU':lang==='bilingual'?'МЕНЮ · MENU':'МЕНЮ';poster.innerHTML=`<h2 class="poster-title">${title}</h2><div class="poster-items poster-two-columns">${cart.map(x=>`<article class="poster-item"><span class="poster-orb">${typeIcon(x)}</span><div class="poster-item-copy"><h4>${esc(x.name)}</h4><p>${esc(x.description)}</p></div><b class="poster-price">${money(x.price)}</b></article>`).join('')}</div>`}
  function persist(){localStorage.setItem('menuCart',JSON.stringify(cart));renderCart();drawPoster();$$('[data-step=design],[data-step=export]').forEach(b=>b.disabled=!cart.length);updateCaesar();if(window.USER_AUTH)fetch('/api/menu/',{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':csrf()},body:JSON.stringify({items:cart})}).catch(()=>{})}
  function renderCart(){const el=$('#cart-items');el.innerHTML=cart.length?cart.map((x,i)=>`<div class="cart-row"><span>${esc(x.category)} · ${esc(x.name)}</span><span><button data-move="up" data-i="${i}">↑</button><button data-move="down" data-i="${i}">↓</button><button data-remove="${i}">×</button></span></div>`).join(''):'<p class="text-sm text-ink/50 mt-4">Добавьте блюда из нескольких генераций.</p>';if(!cart.length){$('#cart-summary').innerHTML='';return}const margins=cart.map(x=>Number(x.margin||0)),profits=cart.map(x=>Number(x.price)-Number(x.food_cost||0));const max=Math.max(...profits),min=Math.min(...profits);$('#cart-summary').innerHTML=`Средняя маржа: <b>${(margins.reduce((a,b)=>a+b,0)/margins.length).toFixed(1)}%</b><br>Самая прибыльная: ${esc(cart[profits.indexOf(max)].name)}<br>Наименее прибыльная: ${esc(cart[profits.indexOf(min)].name)}`}
  async function generate(){const btn=$('#generate-btn'), controller=new AbortController(), timer=setTimeout(()=>controller.abort(),65000), slow=setTimeout(()=>{results.innerHTML='<div class="loading-state">Сервер просыпается. Это может занять до минуты…</div>'},5000);btn.disabled=true;results.innerHTML='<div class="loading-state">ИИ изучает концепцию и считает экономику…</div>';try{const r=await fetch(fullSet?'/api/generate-set/':'/api/generate/',{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':csrf()},body:JSON.stringify(payload()),signal:controller.signal});const data=await r.json();if(!r.ok)throw Error(data.error||'Ошибка генерации');const shown=JSON.parse(sessionStorage.getItem('shownDishes')||'[]');sessionStorage.setItem('shownDishes',JSON.stringify([...new Set([...shown,...data.items.map(x=>x.name)])]));plateState.generated=true;updateCaesar('dishes');plateReact();render(data.items,data.warning);go('dishes')}catch(e){results.innerHTML=`<div class="soft-warning">${e.name==='AbortError'?'Сервер отвечает слишком долго. Попробуйте ещё раз через минуту.':esc(e.message)}</div>`;plateReact('soft')}finally{clearTimeout(timer);clearTimeout(slow);btn.disabled=false;fullSet=false}}
  form.addEventListener('submit',e=>{e.preventDefault();if(!form.reportValidity())return;generate()});$('#generate-set-btn').onclick=()=>{if(!form.reportValidity())return;fullSet=true;generate()};form.margin.oninput=e=>$('#margin-output').textContent=e.target.value+'%';form.language.onchange=drawPoster;
  results.onclick=e=>{if(e.target.closest('summary'))plateReact('soft');const b=e.target.closest('.cart-toggle');if(!b)return;const item=latest[+b.dataset.index],i=cart.findIndex(x=>x.name===item.name);if(i>=0)cart.splice(i,1);else cart.push(item);persist();updateCaesar();plateReact(i>=0?'soft':'tap');render(latest)};
  $('#cart-items').onclick=e=>{const i=Number(e.target.dataset.remove??e.target.dataset.i);if(Number.isNaN(i))return;if(e.target.dataset.remove!==undefined)cart.splice(i,1);else{const j=e.target.dataset.move==='up'?i-1:i+1;if(j>=0&&j<cart.length)[cart[i],cart[j]]=[cart[j],cart[i]]}persist()};

  const steps=['concept','dishes','design','export'];
  function go(step,push=true){
    if((step==='design'||step==='export')&&!cart.length)return;
    $$('.wizard-panel').forEach(panel=>panel.classList.toggle('active',panel.dataset.panel===step));
    $$('.wizard-nav button').forEach(button=>button.classList.toggle('active',button.dataset.step===step));
    plateState.final=step==='export';
    document.body.classList.toggle('final-menu-active',plateState.final);
    updateCaesar(step);
    if(push)history.pushState({step},'',`#${step}`);
    requestAnimationFrame(()=>{
      const target=$(`#${step}`);
      if(target)window.scrollTo({top:Math.max(0,target.offsetTop-92),behavior:'smooth'});
    });
  }
  $$('.wizard-nav button').forEach(button=>button.onclick=()=>go(button.dataset.step));
  $$('.wizard-start').forEach(link=>link.onclick=event=>{event.preventDefault();go('concept')});
  window.onpopstate=()=>go(location.hash.slice(1)||'concept',false);
  $$('.template-tab').forEach(t=>t.onclick=()=>{$$('.template-tab').forEach(x=>x.classList.remove('active'));t.classList.add('active');preview.className=`menu-poster ${t.dataset.template} mt-8`;plateState.design=true;updateCaesar('design');plateReact();drawPoster()});$('#toggle-templates').onclick=e=>{const open=$('.poster-tabs').classList.toggle('expanded');e.target.textContent=open?'Свернуть':'Показать все шаблоны (17)';plateReact('soft')};
  $('#print-menu').onclick=()=>window.print();$('#download-menu').onclick=async()=>{const input=$('#cafe-name'),span=document.createElement('span');span.className=input.className;span.textContent=input.value;span.style.cssText=getComputedStyle(input).cssText;input.replaceWith(span);const fmt=$('#export-format').value;preview.dataset.format=fmt;const url=$('#qr-url').value;let qr;if(url&&window.QRCode){qr=$('#qr-canvas');qr.hidden=false;await QRCode.toCanvas(qr,url,{width:110});preview.append(qr)}try{const canvas=await html2canvas(preview,{scale:2,backgroundColor:null});const a=document.createElement('a');a.download=`menu-${fmt}.png`;a.href=canvas.toDataURL();a.click()}finally{span.replaceWith(input);qr?.remove();drawPoster()}};
  $$('.flow-next').forEach(button=>button.onclick=()=>{const target=$(`#${button.dataset.target}`);if(target)target.scrollIntoView({behavior:'smooth',block:'start'});plateReact('soft')});
  document.addEventListener('pointerdown',event=>{const target=event.target.closest('button,.template-tab,.dish-card summary,.cart-row button');if(target){target.classList.remove('press-pop');void target.offsetWidth;target.classList.add('press-pop')}});
  const sectionObserver=new IntersectionObserver(entries=>{entries.forEach(entry=>{if(!entry.isIntersecting)return;const step=entry.target.id;if(['concept','dishes','design','export'].includes(step)){currentStep=step;$$('.wizard-nav button').forEach(button=>button.classList.toggle('active',button.dataset.step===step));plateState.final=step==='export'&&cart.length>0;document.body.classList.toggle('final-menu-active',plateState.final);updateCaesar(step)}})},{rootMargin:'-35% 0px -50% 0px'});
  $$('.scroll-section').forEach(section=>sectionObserver.observe(section));
  refreshCategories();renderCart();drawPoster();persist();updateCaesar();updatePlateTurn();
})();
