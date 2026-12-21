// Serveur d'essai : une base « Firebase » locale (firebase-server) + les fichiers de la page.
// usage : node serveur.js [portBase] [portPage]
const FirebaseServer = require('./srv/node_modules/firebase-server');
const http = require('http'), fs = require('fs'), path = require('path');
const portBase = parseInt(process.argv[2] || '5555', 10), portPage = parseInt(process.argv[3] || '8765', 10);
let base = new FirebaseServer(portBase, '127.0.0.1:' + portBase, {});
const SITE = fs.existsSync(path.join(__dirname, '..', 'site', 'index.html')) ? path.join(__dirname, '..', 'site') : path.join(__dirname, '..');
const SDK = path.join(__dirname, 'node_modules', 'firebase');
const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.png': 'image/png' };
http.createServer(async (req, res) => {
  const u = new URL(req.url, 'http://x');
  try {
    if (u.pathname === '/__base') {                       // contenu de la base, pour les contrôles
      const v = await base.getValue(); res.writeHead(200, { 'content-type': 'application/json' }); res.end(JSON.stringify(v)); return;
    }
    if (u.pathname === '/__regles') {                     // change les règles d'accès (essais de refus)
      let corps = ''; req.on('data', d => corps += d);
      req.on('end', () => { base.setRules(JSON.parse(corps)); res.end('règles posées'); });
      return;
    }
    if (u.pathname === '/__coupe') {                      // coupe la base (essai de perte de connexion)
      await base.close(); res.end('coupée'); return;
    }
    if (u.pathname === '/__relance') {                    // relance la base avec le contenu donné
      let corps = ''; req.on('data', d => corps += d);
      req.on('end', () => { base = new FirebaseServer(portBase, '127.0.0.1:' + portBase, corps ? JSON.parse(corps) : {}); res.end('relancée'); });
      return;
    }
    let f = u.pathname === '/' ? '/index.html' : u.pathname;
    let chemin = f.startsWith('/sdk/') ? path.join(SDK, f.slice(5)) : f.startsWith('/essai/') ? path.join(__dirname, f.slice(7)) : path.join(SITE, f);
    const data = fs.readFileSync(chemin);
    res.writeHead(200, { 'content-type': TYPES[path.extname(chemin)] || 'application/octet-stream', 'cache-control': 'no-store' });
    res.end(data);
  } catch (e) { res.writeHead(404); res.end('introuvable'); }
}).listen(portPage, '127.0.0.1', () => console.log('prêt', portBase, portPage));
