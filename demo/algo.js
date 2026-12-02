// Port langsung dari tsp_algoritma_v2.py (perilaku dan urutan pemecah seri dibuat identik).
const INF = Infinity;
function biayaRute(C, r) { let s = 0; for (let k = 0; k < r.length - 1; k++) s += C[r[k]][r[k + 1]]; return s; }

// ---- brute force: permutasi leksikografis (sama dengan itertools.permutations), bisa dicicil
function bruteForceMulai(C) {
  const n = C.length, p = []; for (let v = 1; v < n; v++) p.push(v);
  return { C, n, p, terbaik: INF, rute: null, jumlah: 0, selesai: n < 2 };
}
function bruteForceLangkah(st, maks) {
  const { C, p } = st, m = p.length;
  let k = 0;
  while (!st.selesai && k < maks) {
    let b = C[0][p[0]];
    for (let t = 0; t < m - 1; t++) b += C[p[t]][p[t + 1]];
    b += C[p[m - 1]][0];
    st.jumlah++; k++;
    if (b < st.terbaik) { st.terbaik = b; st.rute = p.slice(); }
    let i = m - 2; while (i >= 0 && p[i] >= p[i + 1]) i--;
    if (i < 0) { st.selesai = true; break; }
    let j = m - 1; while (p[j] <= p[i]) j--;
    [p[i], p[j]] = [p[j], p[i]];
    for (let a = i + 1, z = m - 1; a < z; a++, z--) [p[a], p[z]] = [p[z], p[a]];
  }
  return st;
}
function bruteForce(C) {
  const st = bruteForceMulai(C); while (!st.selesai) bruteForceLangkah(st, 1e6);
  return { rute: [0, ...st.rute, 0], biaya: st.terbaik, ruang: st.jumlah };
}

// ---- branch and bound (reduced cost matrix, least cost search)
function reduksi(M) {
  const n = M.length; let r = 0;
  for (let i = 0; i < n; i++) {
    const row = M[i]; let m = INF; for (let j = 0; j < n; j++) if (row[j] < m) m = row[j];
    if (m > 0 && m < INF) { for (let j = 0; j < n; j++) row[j] -= m; r += m; }
  }
  for (let j = 0; j < n; j++) {
    let m = INF; for (let i = 0; i < n; i++) if (M[i][j] < m) m = M[i][j];
    if (m > 0 && m < INF) { for (let i = 0; i < n; i++) M[i][j] -= m; r += m; }
  }
  return r;
}
class Heap {   // min-heap berdasarkan (c, urut), sama seperti heapq pada tuple Python
  constructor() { this.a = []; }
  get size() { return this.a.length; }
  lt(x, y) { return x.c < y.c || (x.c === y.c && x.u < y.u); }
  push(x) { const a = this.a; a.push(x); let i = a.length - 1;
    while (i > 0) { const p = (i - 1) >> 1; if (this.lt(a[i], a[p])) { [a[i], a[p]] = [a[p], a[i]]; i = p; } else break; } }
  pop() { const a = this.a, top = a[0], last = a.pop();
    if (a.length) { a[0] = last; let i = 0;
      for (;;) { const l = 2 * i + 1, r = l + 1; let s = i;
        if (l < a.length && this.lt(a[l], a[s])) s = l; if (r < a.length && this.lt(a[r], a[s])) s = r;
        if (s === i) break; [a[i], a[s]] = [a[s], a[i]]; i = s; } }
    return top; }
}
function branchAndBound(C, opsi = {}) {
  const n = C.length, batasAntrian = opsi.batasAntrian ?? 150000, maksJejak = opsi.maksJejak ?? 40;
  const A = C.map((row, i) => row.map((v, j) => (i === j ? INF : v)));
  const cAkar = reduksi(A);
  let urut = 0;
  const q = new Heap(); q.push({ c: cAkar, u: urut++, rute: [0], M: A });
  let batasAtas = opsi.batasAtasAwal ?? INF, ruteTerbaik = opsi.ruteAwal ?? null;
  let dibangkitkan = 1, diekspansi = 0, maksAntrian = 1;
  const jejak = [];
  const hasil = (status, rute, biaya, lb) => ({ status, rute, biaya, cAkar, batasBawah: lb, ruang: dibangkitkan,
    dibangkitkan, diekspansi, maksAntrian, jejak });
  while (q.size) {
    if (q.size > batasAntrian) return hasil("berhenti", ruteTerbaik, batasAtas, q.a[0].c);
    const s = q.pop(), { c, rute, M } = s;
    if (rute.length === n) return hasil("optimal", [...rute, 0], c, c);
    if (c >= batasAtas) break;
    diekspansi++;
    const i = rute[rute.length - 1], anak = [];
    for (let j = 1; j < n; j++) {
      if (rute.includes(j)) continue;
      let biaya, B = null; const ruteBaru = [...rute, j];
      if (rute.length + 1 === n) biaya = biayaRute(C, [...ruteBaru, 0]);
      else {
        B = M.map(r => r.slice());
        for (let k = 0; k < n; k++) { B[i][k] = INF; B[k][j] = INF; }
        B[j][0] = INF;
        biaya = c + M[i][j] + reduksi(B);
      }
      dibangkitkan++; anak.push([j, biaya]);
      if (biaya < batasAtas) {
        q.push({ c: biaya, u: urut++, rute: ruteBaru, M: B });
        if (ruteBaru.length === n) { batasAtas = biaya; ruteTerbaik = [...ruteBaru, 0]; }
      }
    }
    if (q.size > maksAntrian) maksAntrian = q.size;
    if (jejak.length < maksJejak) jejak.push({ simpul: rute.slice(), c, anak, antrian: q.size });
  }
  return hasil("optimal", ruteTerbaik, batasAtas, batasAtas);
}

// ---- program dinamis Held-Karp (bitmask)
function programDinamis(C) {
  const n = C.length, m = n - 1, PENUH = (1 << m) - 1, S2 = 1 << m;
  const f = new Float64Array(S2 * m).fill(INF), asal = new Int8Array(S2 * m).fill(-1);
  for (let j = 0; j < m; j++) f[(1 << j) * m + j] = C[0][j + 1];
  let status = m;
  for (let S = 1; S < S2; S++) {
    for (let j = 0; j < m; j++) {
      const nilai = f[S * m + j];
      if (nilai === INF || !((S >> j) & 1)) continue;
      const Cj = C[j + 1];
      for (let k = 0; k < m; k++) {
        if ((S >> k) & 1) continue;
        const T = S | (1 << k), idx = T * m + k, kand = nilai + Cj[k + 1];
        if (kand < f[idx]) { if (f[idx] === INF) status++; f[idx] = kand; asal[idx] = j; }
      }
    }
  }
  let biaya = INF, akhir = -1;
  for (let j = 0; j < m; j++) { const v = f[PENUH * m + j] + C[j + 1][0]; if (v < biaya) { biaya = v; akhir = j; } }
  const rute = []; let S = PENUH, j = akhir;
  while (j !== -1) { rute.push(j + 1); const sb = S; S = S & ~(1 << j); j = asal[sb * m + j]; }
  rute.reverse();
  return { rute: [0, ...rute, 0], biaya, ruang: status };
}

// ---- heuristik
function nearestNeighbor(C) {
  const n = C.length, rute = [0], kunj = new Set([0]);
  while (rute.length < n) {
    const i = rute[rute.length - 1]; let best = -1;
    for (let v = 0; v < n; v++) if (!kunj.has(v) && (best < 0 || C[i][v] < C[i][best])) best = v;
    rute.push(best); kunj.add(best);
  }
  rute.push(0);
  return { rute, biaya: biayaRute(C, rute), ruang: 1 };
}
function cheapestInsertion(C) {
  const n = C.length;
  if (n === 2) return { rute: [0, 1, 0], biaya: C[0][1] + C[1][0], ruang: 1 };
  let k = 1; for (let v = 2; v < n; v++) if (C[0][v] + C[v][0] < C[0][k] + C[k][0]) k = v;
  const tur = [0, k, 0], sisa = new Set(); for (let v = 1; v < n; v++) if (v !== k) sisa.add(v);
  while (sisa.size) {
    let tb = null;
    for (const v of [...sisa].sort((a, b) => a - b))
      for (let p = 0; p < tur.length - 1; p++) {
        const a = tur[p], b = tur[p + 1], d = C[a][v] + C[v][b] - C[a][b];
        if (tb === null || d < tb[0]) tb = [d, v, p];
      }
    tur.splice(tb[2] + 1, 0, tb[1]); sisa.delete(tb[1]);
  }
  return { rute: tur, biaya: biayaRute(C, tur), ruang: 1 };
}
function pencarianLokal(C, ruteAwal) {
  let t = ruteAwal.slice(0, -1); const n = t.length; let langkah = 0;
  for (;;) {
    const F = new Array(n + 1).fill(0), B = new Array(n + 1).fill(0);
    for (let k = 0; k < n; k++) { const a = t[k], b = t[(k + 1) % n]; F[k + 1] = F[k] + C[a][b]; B[k + 1] = B[k] + C[b][a]; }
    let membaik = false;
    outer2: for (let i = 1; i < n - 1; i++) {
      const a = t[i - 1];
      for (let j = i + 1; j < n; j++) {
        const c = t[j], d = t[(j + 1) % n];
        const lama = C[a][t[i]] + (F[j] - F[i]) + C[c][d], baru = C[a][c] + (B[j] - B[i]) + C[t[i]][d];
        if (baru < lama) { t = [...t.slice(0, i), ...t.slice(i, j + 1).reverse(), ...t.slice(j + 1)]; membaik = true; break outer2; }
      }
    }
    if (!membaik) {
      outerOr: for (const L of [1, 2, 3])
        for (let i = 1; i < n - L + 1; i++) {
          const seg = t.slice(i, i + L), a = t[i - 1], b = t[(i + L) % n];
          const hemat = C[a][seg[0]] + C[seg[L - 1]][b] - C[a][b];
          const sisa = [...t.slice(0, i), ...t.slice(i + L)], m = sisa.length;
          for (let p = 0; p < m; p++) {
            if (p === i - 1) continue;
            const x = sisa[p], y = sisa[(p + 1) % m];
            if (C[x][seg[0]] + C[seg[L - 1]][y] - C[x][y] < hemat) {
              t = [...sisa.slice(0, p + 1), ...seg, ...sisa.slice(p + 1)]; membaik = true; break outerOr;
            }
          }
        }
    }
    if (!membaik) break;
    langkah++;
  }
  const k0 = t.indexOf(0); t = [...t.slice(k0), ...t.slice(0, k0), 0];
  return { rute: t, biaya: biayaRute(C, t), ruang: 1, langkah };
}
const nnLS = C => pencarianLokal(C, nearestNeighbor(C).rute);
const ciLS = C => pencarianLokal(C, cheapestInsertion(C).rute);
if (typeof module !== "undefined") module.exports = { INF, biayaRute, bruteForce, bruteForceMulai, bruteForceLangkah,
  branchAndBound, programDinamis, nearestNeighbor, cheapestInsertion, pencarianLokal, nnLS, ciLS };
