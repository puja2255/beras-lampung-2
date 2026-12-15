(() => {
  const data = window.BERASLAM_DATA;
  const idr = new Intl.NumberFormat('id-ID', { maximumFractionDigits: 0 });
  const dec = new Intl.NumberFormat('id-ID', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  const one = (selector, root = document) => root.querySelector(selector);
  const all = (selector, root = document) => [...root.querySelectorAll(selector)];

  function svgLine(points, color, width, dash = '') {
    return `<polyline points="${points}" fill="none" stroke="${color}" stroke-width="${width}" stroke-linecap="round" stroke-linejoin="round" ${dash ? `stroke-dasharray="${dash}"` : ''}/>`;
  }

  function renderTrendChart() {
    const host = one('#trendChart');
    if (!host) return;
    const W = 1080, H = 270, pad = { l: 42, r: 38, t: 17, b: 31 };
    const innerW = W - pad.l - pad.r, innerH = H - pad.t - pad.b;
    const prices = data.monthly.map(d => d.price);
    const rains = data.monthly.map(d => d.rain);
    const minPrice = .955, maxPrice = 1.035, maxRain = 500;
    const x = i => pad.l + (i / (data.monthly.length - 1)) * innerW;
    const yPrice = v => pad.t + (maxPrice - v) / (maxPrice - minPrice) * innerH;
    const yRain = v => pad.t + (maxRain - v) / maxRain * innerH;
    const pricePts = prices.map((v, i) => `${x(i).toFixed(1)},${yPrice(v).toFixed(1)}`).join(' ');
    const rainPts = rains.map((v, i) => `${x(i).toFixed(1)},${yRain(v).toFixed(1)}`).join(' ');
    const grid = [.96, .98, 1.00, 1.02].map(v => `<line x1="${pad.l}" y1="${yPrice(v)}" x2="${W-pad.r}" y2="${yPrice(v)}" stroke="#e8ece6" stroke-width="1"/><text x="${pad.l-10}" y="${yPrice(v)+3}" text-anchor="end" fill="#9aa9a0" font-size="10" font-family="DM Mono, monospace">${v.toFixed(2)}</text>`).join('');
    const dryBands = data.monthly.map((d, i) => d.dry ? `<rect x="${x(i)-innerW/(data.monthly.length-1)/2}" y="${pad.t}" width="${innerW/(data.monthly.length-1)}" height="${innerH}" fill="#ebca7e" opacity=".16"/>` : '').join('');
    const labels = data.monthly.map((d, i) => (i % 4 === 0 || i === data.monthly.length - 1) ? `<text x="${x(i)}" y="${H-7}" text-anchor="middle" fill="#9aa9a0" font-size="9" font-family="DM Mono, monospace">${d.month}</text>` : '').join('');
    const points = data.monthly.map((d, i) => `<circle cx="${x(i)}" cy="${yPrice(d.price)}" r="${i === data.monthly.length-1 ? 4 : 2.6}" fill="#2f5d50" stroke="#fcfcfa" stroke-width="${i === data.monthly.length-1 ? 2 : 1}"><title>${d.month}: harga relatif ${dec.format(d.price)}; curah hujan ${dec.format(d.rain)} mm${d.dry ? '; indikasi kering' : ''}</title></circle>`).join('');
    host.innerHTML = `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Grafik harga relatif dan curah hujan bulanan"><defs><linearGradient id="priceArea" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2f5d50" stop-opacity=".12"/><stop offset="1" stop-color="#2f5d50" stop-opacity="0"/></linearGradient></defs>${dryBands}${grid}<path d="M ${pricePts.replaceAll(' ', ' L ')} L ${x(data.monthly.length-1)} ${pad.t+innerH} L ${x(0)} ${pad.t+innerH} Z" fill="url(#priceArea)"/>${svgLine(pricePts, '#2f5d50', 2.6)}${svgLine(rainPts, '#86ad9a', 1.8, '5 5')}${points}${labels}<text x="${W-pad.r}" y="${pad.t+10}" text-anchor="end" fill="#9aa9a0" font-size="9" font-family="DM Mono, monospace">mm</text></svg>`;
  }

  function renderMetrics(dataset = 'tanpa_anomali') {
    const rows = data.metrics.filter(d => d.data === dataset);
    const tbody = one('#metricsTable');
    const best = dataset === 'tanpa_anomali' ? 'S1_tanpa_cuaca-RF' : 'S3_cuaca_lengkap_elnino-RF';
    tbody.innerHTML = rows.map(row => {
      const key = `${row.scenario}-${row.model}`;
      const isBest = key === best;
      return `<tr class="${isBest ? 'best-row' : ''}"><td>${row.label}</td><td><span>${row.model}</span>${row.model === 'RF' ? 'Random Forest' : 'Linear Regression'}</td><td>${dec.format(row.mae)}</td><td>${dec.format(row.rmse)}</td><td>${row.r2.toFixed(3)}</td><td>${dec.format(row.mape)}%</td></tr>`;
    }).join('');
    one('#datasetLabel').textContent = dataset === 'tanpa_anomali' ? 'Versi utama' : 'Pembanding';
  }

  function renderBars() {
    const importanceHost = one('#importanceBars');
    const maxImportance = data.importance[0].value;
    importanceHost.innerHTML = data.importance.slice(0, 8).map(item => `<div class="bar-row"><span class="bar-label" title="${item.name}">${item.label}</span><div class="bar-track"><div class="bar-fill" style="width:${(item.value/maxImportance*100).toFixed(1)}%"></div></div><span class="bar-number">${(item.value*100).toFixed(1)}%</span></div>`).join('');
    const coefficientHost = one('#coefficientBars');
    const maxCoef = Math.max(...data.coefficients.map(d => Math.abs(d.value)));
    coefficientHost.innerHTML = data.coefficients.slice(0, 7).map(item => `<div class="bar-row"><span class="bar-label" title="${item.name}">${item.label}</span><div class="bar-track"><div class="bar-fill" style="width:${(Math.abs(item.value)/maxCoef*100).toFixed(1)}%"></div></div><span class="bar-number">${item.value > 0 ? '+' : ''}${dec.format(item.value)}</span></div>`).join('');
  }

  function renderPrediction(result) {
    const price = one('#resultPrice');
    price.innerHTML = `Rp ${idr.format(result.estimate)}<span>/kg</span>`;
    price.classList.remove('result-updated');
    requestAnimationFrame(() => price.classList.add('result-updated'));
    one('#resultRange').textContent = `Rentang indikatif Rp ${idr.format(result.low)} — Rp ${idr.format(result.high)}`;
    one('#resultModel').textContent = `${result.model} · ${result.scenario.startsWith('S1') ? 'S1' : result.scenario.startsWith('S2') ? 'S2' : 'S3'}`;
    one('#resultScenario').textContent = result.scenario.startsWith('S1') ? 'S1 tanpa cuaca' : result.scenario.startsWith('S2') ? 'S2 harian' : 'S3 lengkap';
    const dry = result.inputs.dry;
    one('#resultTitle').textContent = dry ? 'Tekanan harga moderat' : 'Tekanan harga lebih stabil';
    one('#resultText').textContent = dry ? 'Kondisi kering terdeteksi. Dalam snapshot ini, sinyal pasar lebih dominan daripada proxy cuaca dalam menentukan harga.' : 'Tidak ada indikasi kering. Estimasi terutama mengikuti komoditas, wilayah, dan jenis pasar yang dipilih.';
  }

  async function handlePrediction(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const raw = Object.fromEntries(new FormData(form).entries());
    const payload = { ...raw, temp:Number(raw.temp), rain:Number(raw.rain), humidity:Number(raw.humidity), rainRatio:Number(raw.rainRatio), dry:form.elements.dry.checked };
    const button = one('.full-button', form);
    const original = button.innerHTML;
    button.innerHTML = 'Menghitung <span>…</span>';
    button.disabled = true;
    form.setAttribute('aria-busy', 'true');
    one('.form-status', form).innerHTML = '<span class="pulse"></span> menghitung';
    try {
      const response = await fetch('/api/predict', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) });
      const result = await response.json();
      if (!response.ok) throw new Error('Gagal menghitung');
      one('#predictionResult').classList.remove('has-error');
      renderPrediction(result);
    } catch (error) {
      one('#resultText').textContent = 'Server simulasi belum merespons. Coba lagi dalam beberapa saat.';
      one('#predictionResult').classList.add('has-error');
    } finally {
      button.disabled = false;
      button.innerHTML = original;
      form.removeAttribute('aria-busy');
      one('.form-status', form).innerHTML = '<span class="pulse"></span> siap digunakan';
    }
  }

  function wireInteractions() {
    all('.segment').forEach(button => button.addEventListener('click', () => {
      all('.segment').forEach(item => item.classList.remove('active'));
      button.classList.add('active');
      all('.segment').forEach(item => item.setAttribute('aria-selected', String(item === button)));
      renderMetrics(button.dataset.dataset);
    }));
    one('#predictForm').addEventListener('submit', handlePrediction);
    const mobileMenu = one('#mobileMenu');
    const sidebar = one('#sidebar');
    const setMenu = open => {
      sidebar.classList.toggle('open', open);
      mobileMenu.setAttribute('aria-expanded', String(open));
      mobileMenu.setAttribute('aria-label', open ? 'Tutup navigasi' : 'Buka navigasi');
      document.body.classList.toggle('menu-open', open);
    };
    mobileMenu.setAttribute('aria-expanded', 'false');
    mobileMenu.addEventListener('click', () => setMenu(!sidebar.classList.contains('open')));
    all('.nav-link').forEach(link => link.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', event => { if (event.key === 'Escape') setMenu(false); });
    document.addEventListener('click', event => {
      if (sidebar.classList.contains('open') && !sidebar.contains(event.target) && !mobileMenu.contains(event.target)) setMenu(false);
    });
    const sections = all('section[id]');
    const links = all('.nav-link');
    const observer = new IntersectionObserver(entries => entries.forEach(entry => { if (entry.isIntersecting) { links.forEach(link => link.classList.toggle('active', link.getAttribute('href') === `#${entry.target.id}` || (entry.target.id === 'overview' && link.getAttribute('href') === '#overview'))); } }), { rootMargin:'-30% 0px -55% 0px' });
    sections.forEach(section => observer.observe(section));
  }

  renderTrendChart();
  renderMetrics();
  renderBars();
  wireInteractions();
})();
