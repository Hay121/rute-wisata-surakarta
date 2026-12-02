const A = require('./algo.js'), fs = require('fs'), path = require('path');
const R = __dirname + '/../';
const D = JSON.parse(fs.readFileSync(R + 'data_surakarta.json')); const C = D.jarak_m;
let salah = 0, cek = 0;
const H = [[A.INF,20,30,10,11],[15,A.INF,16,4,2],[3,5,A.INF,2,4],[19,6,18,A.INF,3],[16,4,7,16,A.INF]];
const hb = A.branchAndBound(H);
console.log('Horowitz', hb.cAkar, JSON.stringify(hb.jejak[0].anak), hb.biaya, hb.rute.map(v=>v+1).join('-'),
  'BF', A.bruteForce(H).biaya, 'PD', A.programDinamis(H).biaya, 'NN', A.nearestNeighbor(H).biaya, 'CI', A.cheapestInsertion(H).biaya,
  'NNLS', A.nnLS(H).biaya, 'CILS', A.ciLS(H).biaya);
for (const f of fs.readdirSync(R + 'hasil_v2/surakarta').sort()) {
  const x = JSON.parse(fs.readFileSync(R + 'hasil_v2/surakarta/' + f));
  const s = x.simpul.split(' ').map(Number), M = s.map(i => s.map(j => C[i][j]));
  const r = { pd: A.programDinamis(M), nn: A.nearestNeighbor(M), ci: A.cheapestInsertion(M), nnls: A.nnLS(M), cils: A.ciLS(M), bnb: A.branchAndBound(M) };
  const banding = [['pd_m', r.pd.biaya], ['pd_status', r.pd.ruang], ['nn_m', r.nn.biaya], ['ci_m', r.ci.biaya], ['nnls_m', r.nnls.biaya],
    ['cils_m', r.cils.biaya], ['bnb_m', r.bnb.biaya], ['bnb_dibangkitkan', r.bnb.dibangkitkan], ['bnb_diekspansi', r.bnb.diekspansi], ['bnb_maks_antrian', r.bnb.maksAntrian]];
  if (x.n <= 9) banding.push(['pd_m', A.bruteForce(M).biaya]);
  for (const [k, v] of banding) { cek++; if (x[k] !== v) { salah++; console.log('BEDA', f, k, x[k], v); } }
}
for (const f of fs.readdirSync(R + 'hasil_v2/tsplib').sort()) {
  const x = JSON.parse(fs.readFileSync(R + 'hasil_v2/tsplib/' + f, 'utf8').replace(/Infinity/g, 'null'));
  const teks = fs.readFileSync(R + 'tsplib/' + x.nama + '.atsp', 'utf8').split(/\s+/);
  const dim = x.n, i0 = teks.indexOf('EDGE_WEIGHT_SECTION') + 1;
  const ang = teks.slice(i0).filter(t => /^-?\d+$/.test(t)).map(Number);
  const M = []; for (let i = 0; i < dim; i++) M.push(ang.slice(i * dim, (i + 1) * dim));
  for (const [k, fn] of [['nn_m', A.nearestNeighbor], ['ci_m', A.cheapestInsertion], ['nnls_m', A.nnLS], ['cils_m', A.ciLS]]) {
    cek++; const v = fn(M).biaya; if (x[k] !== v) { salah++; console.log('BEDA', x.nama, k, x[k], v); }
  }
}
const t0 = performance.now(); const b15 = A.branchAndBound(C); const t1 = performance.now(); A.programDinamis(C); const t2 = performance.now();
console.log('15 simpul: B&B', b15.biaya, b15.dibangkitkan, (t1-t0).toFixed(1)+'ms', 'PD', (t2-t1).toFixed(1)+'ms', 'anak akar', JSON.stringify(b15.jejak[0].anak.slice().sort((a,b)=>a[1]-b[1]).slice(0,3)));
const s11 = [0,1,2,3,4,5,6,7,8,9,10], M11 = s11.map(i=>s11.map(j=>C[i][j]));
const t3 = performance.now(); const bf = A.bruteForce(M11); console.log('BF n=11', bf.ruang, bf.biaya, (performance.now()-t3).toFixed(0)+'ms', 'PD', A.programDinamis(M11).biaya);
console.log('cek', cek, 'beda', salah);
