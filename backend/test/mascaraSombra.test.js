// Sombra da linha do cabelo antigo (services/imagem.js, montarMascara): quando o
// corte novo sobe a linha do cabelo, a original tem uma faixa so um pouco mais
// escura (sombra e fios finos) logo abaixo do cabelo. Ela precisa entrar na area
// editavel, senao vira um contorno escuro na testa (visto em 29/11/2026). Mas a
// regra nao pode alcancar a sobrancelha perto da costeleta.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const sharp = require('sharp');
const { montarMascara } = require('../src/services/imagem');

const L = 1024;
const A = 512;

function rgb(pintar) {
  const px = Buffer.alloc(L * A * 3);
  for (let y = 0; y < A; y++) {
    for (let x = 0; x < L; x++) {
      const v = pintar(x, y);
      const p = (y * L + x) * 3;
      px[p] = v; px[p + 1] = v; px[p + 2] = v;
    }
  }
  return sharp(px, { raw: { width: L, height: A, channels: 3 } }).png().toBuffer();
}

function mascara(dentro) {
  const m = Buffer.alloc(L * A);
  for (let y = 0; y < A; y++) for (let x = 0; x < L; x++) if (dentro(x, y)) m[y * L + x] = 255;
  return sharp(m, { raw: { width: L, height: A, channels: 1 } }).png().toBuffer();
}

// Costeleta: colunas 0-59 ate a linha 300, nas duas fotos.
// Sobrancelha: colunas 80-200, linhas 250-270 (a 20 px da costeleta).
const costeleta = (x, y) => x < 60 && y < 300;
const sobrancelha = (x, y) => x >= 80 && x < 200 && y >= 250 && y < 270;

test('mascara: sombra abaixo do cabelo que sumiu entra; sobrancelha perto da costeleta nao', async () => {
  // Original: cabelo ate a linha 120, sombra 120-150 (130), pele 170, sobrancelha 60
  const original = await rgb((x, y) => {
    if (y < 120 || costeleta(x, y)) return 40;
    if (sobrancelha(x, y)) return 60;
    if (y < 150) return 130;
    return 170;
  });
  // Gerada: cabelo so ate a linha 90; pele lisa; sobrancelha um pouco mais clara (90)
  const gerado = await rgb((x, y) => {
    if (y < 90 || costeleta(x, y)) return 40;
    if (sobrancelha(x, y)) return 90;
    return 172;
  });
  const cabeloAntes = await mascara((x, y) => y < 120 || costeleta(x, y));
  const cabeloDepois = await mascara((x, y) => y < 90 || costeleta(x, y));
  const m = await montarMascara({ original, gerado, antes: cabeloAntes, cabeloAntes, cabeloDepois, largura: L, altura: A });
  const px = await sharp(m).extractChannel(0).raw().toBuffer();
  const em = (x, y) => px[y * L + x] > 127;

  // A faixa da sombra, no meio da testa, inteira na mascara
  for (const y of [122, 130, 140, 148]) assert.ok(em(512, y), `sombra na linha ${y}`);
  // Pele limpa longe do cabelo e a sobrancelha ficam com a original
  assert.ok(!em(512, 230), 'pele da testa');
  for (const [x, y] of [[85, 255], [120, 260], [195, 265]]) assert.ok(!em(x, y), `sobrancelha em ${x},${y}`);
});
