// Alinhamento da imagem gerada com a foto original (services/alinhamento.js).
// Imagens sinteticas: a "gerada" e a original com escala, deslocamento, luz e
// desfoque diferentes, como a IA as vezes devolve.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const sharp = require('sharp');
const { alinharGerada, CORRELACAO_MINIMA } = require('../src/services/alinhamento');

const L = 512;
const A = 768;

// Cena com estrutura (retangulos, circulos e gradiente), sempre igual
function cena(seed = 7) {
  let x = seed;
  const rnd = () => { x = (x * 1103515245 + 12345) % 2147483648; return x / 2147483648; };
  const px = Buffer.alloc(L * A * 3);
  for (let y = 0; y < A; y++) {
    for (let i = 0; i < L; i++) {
      const p = (y * L + i) * 3;
      px[p] = 60 + (i * 80) / L; px[p + 1] = 70 + (y * 60) / A; px[p + 2] = 90;
    }
  }
  for (let n = 0; n < 60; n++) {
    const cx = rnd() * L; const cy = rnd() * A; const r = 8 + rnd() * 40;
    const cor = [rnd() * 255, rnd() * 255, rnd() * 255]; const quadrado = rnd() > 0.5;
    for (let y = Math.max(0, Math.floor(cy - r)); y < Math.min(A, cy + r); y++) {
      for (let i = Math.max(0, Math.floor(cx - r)); i < Math.min(L, cx + r); i++) {
        if (!quadrado && (i - cx) ** 2 + (y - cy) ** 2 > r * r) continue;
        const p = (y * L + i) * 3; px[p] = cor[0]; px[p + 1] = cor[1]; px[p + 2] = cor[2];
      }
    }
  }
  return px;
}

// gerada(q) = original(p), com q = c + s*(p - c) + d; `luz` soma a todos os canais
function transformar(px, s, dx, dy, luz = 0) {
  const out = Buffer.alloc(px.length);
  const cx = (L - 1) / 2; const cy = (A - 1) / 2;
  for (let y = 0; y < A; y++) {
    for (let i = 0; i < L; i++) {
      const sx = Math.round(cx + (i - cx - dx) / s); const sy = Math.round(cy + (y - cy - dy) / s);
      const q = (y * L + i) * 3;
      if (sx < 0 || sy < 0 || sx >= L || sy >= A) { out[q] = 128; out[q + 1] = 128; out[q + 2] = 128; continue; }
      const p = (sy * L + sx) * 3;
      for (let k = 0; k < 3; k++) out[q + k] = Math.max(0, Math.min(255, px[p + k] + luz));
    }
  }
  return out;
}

function png(px, blur) {
  const img = sharp(px, { raw: { width: L, height: A, channels: 3 } });
  return (blur ? img.blur(blur) : img).png().toBuffer();
}

// "Cabelo": faixa do topo que a IA pode mudar de verdade
function mascaraTopo() {
  const m = Buffer.alloc(L * A);
  for (let y = 0; y < A * 0.2; y++) for (let i = Math.floor(L * 0.2); i < L * 0.8; i++) m[y * L + i] = 255;
  return sharp(m, { raw: { width: L, height: A, channels: 1 } }).png().toBuffer();
}

test('alinhamento: desfaz escala e deslocamento da gerada, mesmo com luz diferente', async () => {
  const base = cena();
  const original = await png(base);
  const gerado = await png(transformar(base, 1.05, 20, -12, 25), 1);
  const r = await alinharGerada({ original, gerado, mascara: await mascaraTopo(), largura: L, altura: A });
  assert.ok(Math.abs(r.escala - 1.05) < 0.006, `escala ${r.escala}`);
  assert.ok(Math.abs(r.dx * L - 20) < 2, `dx ${r.dx * L}`);
  assert.ok(Math.abs(r.dy * A + 12) < 2, `dy ${r.dy * A}`);
  assert.ok(r.correlacao > 0.8 && r.correlacao > r.semAlinhar + 0.2, `${r.correlacao} x ${r.semAlinhar}`);
  assert.equal(r.confiavel, true);

  // Depois de alinhada, a gerada coincide com a original (longe da borda)
  const o = await sharp(original).raw().toBuffer();
  const g = await sharp(r.png).raw().toBuffer();
  let soma = 0; let n = 0;
  for (let y = 80; y < A - 80; y++) {
    for (let i = 80; i < L - 80; i++) {
      const p = (y * L + i) * 3;
      soma += Math.abs(o[p] - (g[p] - 25)); n++;
    }
  }
  assert.ok(soma / n < 12, `diferenca media ${soma / n}`);
});

test('alinhamento: gerada no mesmo enquadramento fica como esta', async () => {
  const base = cena();
  const r = await alinharGerada({
    original: await png(base), gerado: await png(transformar(base, 1, 0, 0, -20)), mascara: null, largura: L, altura: A,
  });
  assert.ok(Math.abs(r.escala - 1) < 0.004 && Math.abs(r.dx * L) < 1.5 && Math.abs(r.dy * A) < 1.5, JSON.stringify({ ...r, png: undefined }));
  assert.equal(r.confiavel, true);
});

test('alinhamento: gerada sem relacao com a original nao e confiavel', async () => {
  const r = await alinharGerada({
    original: await png(cena(7)), gerado: await png(cena(99)), mascara: await mascaraTopo(), largura: L, altura: A,
  });
  assert.ok(r.correlacao < CORRELACAO_MINIMA, `correlacao ${r.correlacao}`);
  assert.equal(r.confiavel, false);
});
