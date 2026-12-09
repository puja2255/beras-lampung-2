import { Streamlit, RenderData } from "streamlit-component-lib";

const data = window.BERASLAM_DATA;
const idr = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 0 });
const dec = new Intl.NumberFormat('id-ID', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
let lastChatNonce = null;
function setViewportHeight(){ Streamlit.setFrameHeight(Math.max(560, window.innerHeight)); }

function svgLine(points, color, width, dash = '') {
  return `<polyline points="${points}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${dash ? `stroke-dasharray="${dash}"` : ''}/>`;
}
function renderTrendChart() {
  const host = one('#trendChart'); if (!host) return;
  const W=1080,H=270,pad={l:42,r:38,t:17,b:31}; const innerW=W-pad.l-pad.r,innerH=H-pad.t-pad.b;
  const prices=data.monthly.map(d=>d.price), rains=data.monthly.map(d=>d.rain), minPrice=.955,maxPrice=1.035,maxRain=500;
  const x=i=>pad.l+(i/(data.monthly.length-1))*innerW, yPrice=v=>pad.t+(maxPrice-v)/(maxPrice-minPrice)*innerH, yRain=v=>pad.t+(maxRain-v)/maxRain*innerH;
  const pricePts=prices.map((v,i)=>`${x(i).toFixed(1)},${yPrice(v).toFixed(1)}`).join(' '), rainPts=rains.map((v,i)=>`${x(i).toFixed(1)},${yRain(v).toFixed(1)}`).join(' ');
  const grid=[.96,.98,1,1.02].map(v=>`<line x1="${pad.l}" y1="${yPrice(v)}" x2="${W-pad.r}" y2="${yPrice(v)}" stroke="#e8ece6"/><text x="${pad.l-10}" y="${yPrice(v)+3}" text-anchor="end" fill="#9aa9a0" font-size="10" font-family="DM Mono,monospace">${v.toFixed(2)}</text>`).join('');
  const dryBands=data.monthly.map((d,i)=>d.dry?`<rect x="${x(i)-innerW/(data.monthly.length-1)/2}" y="${pad.t}" width="${innerW/(data.monthly.length-1)}" height="${innerH}" fill="#ebca7e" opacity=".16"/>`:'').join('');
  const labels=data.monthly.map((d,i)=>(i%4===0||i===data.monthly.length-1)?`<text x="${x(i)}" y="${H-7}" text-anchor="middle" fill="#9aa9a0" font-size="9" font-family="DM Mono,monospace">${d.month}</text>`:'').join('');
  const points=data.monthly.map((d,i)=>`<circle cx="${x(i)}" cy="${yPrice(d.price)}" r="${i===data.monthly.length-1?4:2.6}" fill="#2f5d50" stroke="#fcfcfa" stroke-width="${i===data.monthly.length-1?2:1}"/>`).join('');
  host.innerHTML=`<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Grafik harga relatif dan curah hujan bulanan"><defs><linearGradient id="priceArea" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2f5d50" stop-opacity=".12"/><stop offset="1" stop-color="#2f5d50" stop-opacity="0"/></linearGradient></defs>${dryBands}${grid}<path d="M ${pricePts.replaceAll(' ',' L ')} L ${x(data.monthly.length-1)} ${pad.t+innerH} L ${x(0)} ${pad.t+innerH} Z" fill="url(#priceArea)"/>${svgLine(pricePts,'#2f5d50',2.6)}${svgLine(rainPts,'#86ad9a',1.8,'5 5')}${points}${labels}</svg>`;
}
function renderMetrics(dataset='tanpa_anomali') {
  const rows=data.metrics.filter(d=>d.data===dataset), tbody=one('#metricsTable'); if (!tbody) return;
  const best=dataset==='tanpa_anomali'?'S1_tanpa_cuaca-RF':'S3_cuaca_lengkap_elnino-RF';
  tbody.innerHTML=rows.map(row=>{const isBest=`${row.scenario}-${row.model}`===best;return `<tr class="${isBest?'best-row':''}"><td>${row.label}</td><td><span>${row.model}</span>${row.model==='RF'?'Random Forest':'Linear Regression'}</td><td>${dec.format(row.mae)}</td><td>${dec.format(row.rmse)}</td><td>${row.r2.toFixed(3)}</td><td>${dec.format(row.mape)}%</td></tr>`}).join('');
  one('#datasetLabel').textContent=dataset==='tanpa_anomali'?'Versi utama':'Pembanding';
}
function renderBars() {
  const ih=one('#importanceBars'), ch=one('#coefficientBars'); if(!ih||!ch)return;
  const mi=data.importance[0].value; ih.innerHTML=data.importance.slice(0,8).map(item=>`<div class="bar-row"><span class="bar-label" title="${item.name}">${item.label}</span><div class="bar-track"><div class="bar-fill" style="width:${(item.value/mi*100).toFixed(1)}%"></div></div><span class="bar-number">${(item.value*100).toFixed(1)}%</span></div>`).join('');
  const mc=Math.max(...data.coefficients.map(d=>Math.abs(d.value))); ch.innerHTML=data.coefficients.slice(0,7).map(item=>`<div class="bar-row"><span class="bar-label" title="${item.name}">${item.label}</span><div class="bar-track"><div class="bar-fill" style="width:${(Math.abs(item.value)/mc*100).toFixed(1)}%"></div></div><span class="bar-number">${item.value>0?'+':''}${dec.format(item.value)}</span></div>`).join('');
}
function renderPrediction(result) {
  if(!result) return; one('#resultPrice').innerHTML=`Rp ${idr.format(result.estimate)}<span>/kg</span>`; one('#resultRange').textContent=`Rentang indikatif Rp ${idr.format(result.low)} — Rp ${idr.format(result.high)}`; one('#resultModel').textContent=`${result.model} · ${result.scenario.startsWith('S1')?'S1':result.scenario.startsWith('S2')?'S2':'S3'}`; one('#resultScenario').textContent=result.scenario.startsWith('S1')?'S1 tanpa cuaca':result.scenario.startsWith('S2')?'S2 harian':'S3 lengkap'; const dry=result.inputs.dry; one('#resultTitle').textContent=dry?'Tekanan harga moderat':'Tekanan harga lebih stabil'; one('#resultText').textContent=dry?'Kondisi kering terdeteksi. Dalam snapshot ini, sinyal pasar lebih dominan daripada proxy cuaca dalam menentukan harga.':'Tidak ada indikasi kering. Estimasi terutama mengikuti komoditas, wilayah, dan jenis pasar yang dipilih.';
}
function emit(value){ Streamlit.setComponentValue({...value,id:`${Date.now()}-${Math.random()}`}); }
function handlePrediction(event){event.preventDefault();const form=event.currentTarget;saveSimulatorInputs();const raw=Object.fromEntries(new FormData(form).entries());const payload={...raw,temp:Number(raw.temp),rain:Number(raw.rain),humidity:Number(raw.humidity),rainRatio:Number(raw.rainRatio),dry:form.elements.dry.checked};const button=one('.full-button',form);button.innerHTML='Menghitung <span>…</span>';button.disabled=true;emit({type:'predict',payload});setTimeout(()=>{button.disabled=false;button.innerHTML='Jalankan prediksi <span>↗</span>'},500)}
function sendChat(form){const input=one('input',form),query=input?.value?.trim();if(!query)return;emit({type:'chat',query});input.value='';}
function setChatOpen(open){const panel=one('#chatPanel');if(!panel)return;panel.classList.toggle('open',open);panel.setAttribute('aria-hidden',String(!open));}
const simulatorStorageKey='beraslam-simulator-inputs-v1';
function saveSimulatorInputs(){const form=one('#predictForm');if(!form)return;const values={};all('input,select',form).forEach(field=>{values[field.name]=field.type==='checkbox'?field.checked:field.value});try{localStorage.setItem(simulatorStorageKey,JSON.stringify(values))}catch{}}
function restoreSimulatorInputs(){const form=one('#predictForm');if(!form)return;try{const values=JSON.parse(localStorage.getItem(simulatorStorageKey)||'{}');all('input,select',form).forEach(field=>{if(!(field.name in values))return;if(field.type==='checkbox')field.checked=Boolean(values[field.name]);else field.value=values[field.name]})}catch{}}
function renderChatTable(table){const host=one('#chatMessages');if(!host||!table?.headers||!table?.rows?.length)return;const headers=table.headers.map(value=>`<th>${String(value)}</th>`).join('');const rows=table.rows.map(row=>`<tr>${row.map(value=>`<td>${String(value)}</td>`).join('')}</tr>`).join('');host.insertAdjacentHTML('beforeend',`<div class="chat-table-wrap"><table class="chat-data-table"><thead><tr>${headers}</tr></thead><tbody>${rows}</tbody></table></div>`)}
function setActiveNav(id){all('.nav-link').forEach(link=>link.classList.toggle('active',link.getAttribute('href')===`#${id}`));}
function wireSectionSpy(){
  const sections=all('.main-content section[id]');
  if(!sections.length||!('IntersectionObserver' in window))return;
  const observer=new IntersectionObserver(entries=>{
    const visible=entries.filter(entry=>entry.isIntersecting).sort((a,b)=>b.intersectionRatio-a.intersectionRatio)[0];
    if(visible)setActiveNav(visible.target.id);
  },{root:null,rootMargin:'-84px 0px -52% 0px',threshold:[0,.15,.35,.6]});
  sections.forEach(section=>observer.observe(section));
}
function wire(){
  all('.segment').forEach(button=>button.addEventListener('click',()=>{all('.segment').forEach(x=>x.classList.remove('active'));button.classList.add('active');renderMetrics(button.dataset.dataset)}));
  restoreSimulatorInputs();all('#predictForm input,#predictForm select').forEach(field=>{field.addEventListener('input',saveSimulatorInputs);field.addEventListener('change',saveSimulatorInputs)});one('#predictForm')?.addEventListener('submit',handlePrediction); one('#mobileMenu')?.addEventListener('click',()=>one('#sidebar').classList.toggle('open')); all('.nav-link').forEach(link=>link.addEventListener('click',()=>{setActiveNav(link.getAttribute('href').slice(1));one('#sidebar').classList.remove('open')}));
  document.addEventListener('click',event=>{const sidebar=one('#sidebar'),menu=one('#mobileMenu');if(window.innerWidth<=780&&sidebar?.classList.contains('open')&&!sidebar.contains(event.target)&&!menu?.contains(event.target))sidebar.classList.remove('open')});
  one('#chatForm')?.addEventListener('submit',e=>{e.preventDefault();setChatOpen(true);sendChat(e.currentTarget)});
  one('#chatTrigger')?.addEventListener('click',e=>{e.stopPropagation();setChatOpen(true)});
  one('#chatClose')?.addEventListener('click',()=>setChatOpen(false));
  document.addEventListener('click',event=>{const panel=one('#chatPanel'),trigger=one('#chatTrigger');if(panel?.classList.contains('open')&&!panel.contains(event.target)&&!trigger?.contains(event.target))setChatOpen(false)});
}
function render(event){const args=event.detail.args||{};if(args.prediction)renderPrediction(args.prediction);if(args.chatAnswer&&args.chatNonce!==lastChatNonce){setChatOpen(true);const box=one('#chatMessages');if(box){if(args.chatQuery)box.insertAdjacentHTML('beforeend',`<div class="chat-bubble user">${args.chatQuery}</div>`);box.insertAdjacentHTML('beforeend',`<div class="chat-bubble bot">${args.chatAnswer}</div>`);renderChatTable(args.chatTable);box.scrollTop=box.scrollHeight;}if(args.chatTarget){setTimeout(()=>{const target=one(`#${args.chatTarget}`);if(target){target.scrollIntoView({behavior:'smooth',block:'start'});setActiveNav(args.chatTarget)}},180)}lastChatNonce=args.chatNonce;}setViewportHeight()}
Streamlit.events.addEventListener(Streamlit.RENDER_EVENT,render); Streamlit.setComponentReady(); setViewportHeight(); window.addEventListener('resize',setViewportHeight);
renderTrendChart();renderMetrics();renderBars();wire();
wireSectionSpy();
