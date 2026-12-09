const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

const root = __dirname;
const port = Number(process.env.PORT || 3000);
const mime = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.ico': 'image/x-icon'
};

function send(res, status, body, contentType = 'text/plain; charset=utf-8') {
  res.writeHead(status, {
    'Content-Type': contentType,
    'Cache-Control': 'no-store',
    'X-Content-Type-Options': 'nosniff'
  });
  res.end(body);
}

function predict(input) {
  const model = input.model === 'LR' ? 'LR' : 'RF';
  const scenario = input.scenario || 'S3_cuaca_lengkap_elnino';
  const commodity = input.commodity || 'Beras Medium';
  const region = input.region || 'Kota Bandar Lampung';
  const market = input.market || 'Pasar Tradisional';
  const temp = Number(input.temp || 28);
  const rain = Number(input.rain || 90);
  const humidity = Number(input.humidity || 78);
  const rainRatio = Number(input.rainRatio || 0.7);
  const dry = Boolean(input.dry);

  const commodityAdj = commodity === 'Beras Premium' ? 1450 : commodity === 'Beras IR64' ? 420 : 0;
  const regionAdj = region === 'Kota Metro' ? -120 : region === 'Lampung Selatan' ? -180 : region === 'Lampung Tengah' ? -80 : 220;
  const marketAdj = market === 'Pasar Modern' ? 680 : market === 'Grosir' ? -330 : 0;
  const dryness = Math.max(0, 1 - rainRatio);
  let weatherAdj;
  if (model === 'LR') {
    weatherAdj = (humidity - 78) * -8.1 + (rain - 90) * 0.24 + (temp - 28) * -12 + (dry ? -105.92 : 0) + (rainRatio - 0.7) * -50.87;
  } else {
    weatherAdj = dryness * 210 + Math.max(0, temp - 29) * 24 - Math.max(0, rain - 260) * 0.12;
    if (scenario === 'S1_tanpa_cuaca') weatherAdj = 0;
    if (scenario === 'S2_cuaca_harian') weatherAdj *= 0.42;
  }
  const scenarioAdj = scenario === 'S1_tanpa_cuaca' ? 0 : scenario === 'S2_cuaca_harian' ? 34 : -18;
  const estimate = Math.round(13650 + commodityAdj + regionAdj + marketAdj + weatherAdj + scenarioAdj);
  const spread = model === 'RF' ? 420 : 520;
  return {
    estimate,
    low: estimate - spread,
    high: estimate + spread,
    model,
    scenario,
    inputs: { commodity, region, market, temp, rain, humidity, rainRatio, dry },
    note: 'Estimasi interaktif berbasis parameter ringkasan notebook; bukan re-fit model produksi karena dataset Excel sumber tidak disertakan pada unggahan.'
  };
}

function handleApi(req, res, parsed) {
  if (parsed.pathname === '/api/health') {
    send(res, 200, JSON.stringify({ ok: true, service: 'beraslam' }), mime['.json']);
    return true;
  }
  if (parsed.pathname === '/api/predict' && req.method === 'POST') {
    let raw = '';
    req.on('data', chunk => { raw += chunk; });
    req.on('end', () => {
      try { return send(res, 200, JSON.stringify(predict(JSON.parse(raw || '{}'))), mime['.json']); }
      catch (error) { return send(res, 400, JSON.stringify({ error: 'Payload prediksi tidak valid.' }), mime['.json']); }
    });
    return true;
  }
  return false;
}

const server = http.createServer((req, res) => {
  const parsed = url.parse(req.url, true);
  if (parsed.pathname.startsWith('/api/')) {
    if (!handleApi(req, res, parsed)) send(res, 404, JSON.stringify({ error: 'Not found' }), mime['.json']);
    return;
  }

  let requestPath = decodeURIComponent(parsed.pathname === '/' ? '/index.html' : parsed.pathname);
  if (requestPath === '/manus-routes.json') requestPath = '/public/manus-routes.json';
  if (requestPath.includes('..')) return send(res, 400, 'Bad request');
  const filePath = path.join(root, requestPath);
  fs.stat(filePath, (error, stat) => {
    if (!error && stat.isFile()) {
      const ext = path.extname(filePath);
      res.writeHead(200, { 'Content-Type': mime[ext] || 'application/octet-stream', 'Cache-Control': 'no-store' });
      fs.createReadStream(filePath).pipe(res);
    } else {
      send(res, 404, 'Not found');
    }
  });
});

server.listen(port, '0.0.0.0', () => console.log(`BerasLam listening on http://0.0.0.0:${port}`));
