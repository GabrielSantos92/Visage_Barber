// Alinhamento da imagem gerada com a foto original.
//
// A composicao (services/imagem.js) copia da imagem gerada so o cabelo e a
// barba, supondo que as duas fotos estao no MESMO enquadramento. Na pratica a
// IA as vezes devolve o rosto um pouco maior ou deslocado (visto em 29/11/2026:
// boca "dupla" na regiao do bigode e sobrancelha colada fora do lugar, porque a
// deteccao de fios antigos marcou a sobrancelha deslocada como "mudanca").
//
// Aqui medimos esse desvio fora da area editavel (rosto, fundo, roupa), onde as
// duas fotos deveriam coincidir, e desfazemos: escala + deslocamento em volta do
// centro. A comparacao usa o gradiente (bordas), que nao muda quando a IA mexe
// na luz. A correlacao final tambem serve de trava: se nem alinhada a gerada
// bate com a original, a IA redesenhou o rosto e o resultado nao pode ir ao
// cliente.

const sharp = require('sharp');

// Abaixo disso a gerada nao corresponde a original nem depois de alinhada.
// Calibrado com folga: deslocamento e luz diferentes ficam bem acima (ver
// test/alinhamento.test.js); o valor real de cada geracao vai para o log.
const CORRELACAO_MINIMA = 0.45;

// Faixa de busca: escala de 0,90 a 1,10 e deslocamento de ate ~8% da largura.
const ESCALA_MAX = 0.10;
const DESLOC_MAX = 0.08;

async function cinzaRaw(buf, w, h) {
  return sharp(buf).resize(w, h, { fit: 'fill' }).removeAlpha().greyscale().raw().toBuffer();
}

// Magnitude do gradiente (Sobel) de uma imagem em tons de cinza.
function gradiente(px, w, h) {
  const g = new Float32Array(w * h);
  for (let y = 1; y < h - 1; y++) {
    for (let x = 1; x < w - 1; x++) {
      const i = y * w + x;
      const gx = (px[i - w + 1] + 2 * px[i + 1] + px[i + w + 1]) - (px[i - w - 1] + 2 * px[i - 1] + px[i + w - 1]);
      const gy = (px[i + w - 1] + 2 * px[i + w] + px[i + w + 1]) - (px[i - w - 1] + 2 * px[i - w] + px[i - w + 1]);
      g[i] = Math.sqrt(gx * gx + gy * gy);
    }
  }
  return g;
}

function amostrar(img, w, h, x, y) {
  if (x < 0 || y < 0 || x > w - 1 || y > h - 1) return NaN;
  const x0 = Math.floor(x); const y0 = Math.floor(y);
  const x1 = Math.min(x0 + 1, w - 1); const y1 = Math.min(y0 + 1, h - 1);
  const fx = x - x0; const fy = y - y0;
  const a = img[y0 * w + x0]; const b = img[y0 * w + x1];
  const c = img[y1 * w + x0]; const d = img[y1 * w + x1];
  return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy;
}

// Correlacao (Pearson) entre o gradiente da original e o da gerada
// transformada, so nos pixels validos. Pixel p da original corresponde, na
// gerada, a c + s*(p - c) + (dx, dy).
function correlacao(o, g, valido, w, h, s, dx, dy, passo = 1) {
  const cx = (w - 1) / 2; const cy = (h - 1) / 2;
  let n = 0; let so = 0; let sg = 0; let soo = 0; let sgg = 0; let sog = 0;
  for (let y = 0; y < h; y += passo) {
    const gy = cy + s * (y - cy) + dy;
    for (let x = 0; x < w; x += passo) {
      const i = y * w + x;
      if (!valido[i]) continue;
      const v = amostrar(g, w, h, cx + s * (x - cx) + dx, gy);
      if (Number.isNaN(v)) continue;
      const a = o[i];
      n++; so += a; sg += v; soo += a * a; sgg += v * v; sog += a * v;
    }
  }
  if (n < 50) return -1;
  const cov = sog - so * sg / n;
  const vo = soo - so * so / n;
  const vg = sgg - sg * sg / n;
  return vo > 0 && vg > 0 ? cov / Math.sqrt(vo * vg) : -1;
}

// Pixels usados na medida: fora da mascara (cabelo e barba podem mudar de
// verdade), com uma margem para a borda do cabelo novo.
async function pixelsValidos(mascara, w, h) {
  const valido = new Uint8Array(w * h).fill(1);
  if (!mascara) return valido;
  const margem = Math.max(2, Math.round(w * 0.04));
  const m = await sharp(mascara).resize(w, h, { fit: 'fill' }).extractChannel(0)
    .blur(Math.max(0.3, margem / 1.175)).threshold(20).raw().toBuffer();
  for (let i = 0; i < valido.length; i++) if (m[i] > 127) valido[i] = 0;
  return valido;
}

async function nivel(original, gerado, mascara, w, h) {
  const [o, g, valido] = await Promise.all([
    cinzaRaw(original, w, h), cinzaRaw(gerado, w, h), pixelsValidos(mascara, w, h),
  ]);
  return { o: gradiente(o, w, h), g: gradiente(g, w, h), valido, w, h };
}

// Busca em grade, do grosso para o fino. dx e dy em fracao da largura/altura.
async function estimarAlinhamento(original, gerado, mascara, largura, altura) {
  const proporcao = altura / largura;
  let melhor = { s: 1, dx: 0, dy: 0, r: -1 };

  const etapas = [
    { w: 96, escalas: 11, passoEscala: 0.02, raio: Math.ceil(96 * DESLOC_MAX) },
    { w: 256, escalas: 9, passoEscala: 0.005, raio: 3 },
    { w: 512, escalas: 5, passoEscala: 0.0025, raio: 2 },
  ];
  for (const [k, e] of etapas.entries()) {
    const h = Math.round(e.w * proporcao);
    const n = await nivel(original, gerado, mascara, e.w, h);
    const base = melhor;
    const meio = (e.escalas - 1) / 2;
    const passo = e.w >= 512 ? 2 : 1; // amostragem no nivel mais fino
    const candidatos = [];
    for (let i = 0; i < e.escalas; i++) {
      const s = k === 0 ? 1 + (i - meio) * e.passoEscala : base.s + (i - meio) * e.passoEscala;
      if (Math.abs(s - 1) > ESCALA_MAX + 1e-9) continue;
      candidatos.push(s);
    }
    const cx0 = k === 0 ? 0 : base.dx * e.w;
    const cy0 = k === 0 ? 0 : base.dy * h;
    // A correlacao de um nivel nao se compara com a de outro: recomeca
    let melhorNivel = { ...base, r: -Infinity };
    for (const s of candidatos) {
      for (let dy = -e.raio; dy <= e.raio; dy++) {
        for (let dx = -e.raio; dx <= e.raio; dx++) {
          const r = correlacao(n.o, n.g, n.valido, e.w, h, s, cx0 + dx, cy0 + dy, passo);
          if (r > melhorNivel.r) melhorNivel = { s, dx: (cx0 + dx) / e.w, dy: (cy0 + dy) / h, r };
        }
      }
    }
    melhor = melhorNivel;
  }

  // Correlacao sem mexer, para o log mostrar quanto o alinhamento ajudou
  const h = Math.round(256 * proporcao);
  const n = await nivel(original, gerado, mascara, 256, h);
  const semAlinhar = correlacao(n.o, n.g, n.valido, 256, h, 1, 0, 0);
  const final = correlacao(n.o, n.g, n.valido, 256, h, melhor.s, melhor.dx * 256, melhor.dy * h);
  return { escala: melhor.s, dx: melhor.dx, dy: melhor.dy, correlacao: final, semAlinhar };
}

// Aplica a transformacao na gerada (tamanho largura x altura). Onde a gerada
// nao cobre (borda), usa a original: fora da mascara o pixel ja vem dela.
async function aplicarAlinhamento(original, gerado, { escala, dx, dy }, largura, altura) {
  const ler = (b) => sharp(b).resize(largura, altura, { fit: 'fill' }).removeAlpha().raw().toBuffer();
  const [o, g] = await Promise.all([ler(original), ler(gerado)]);
  const saida = Buffer.alloc(largura * altura * 3);
  const cx = (largura - 1) / 2; const cy = (altura - 1) / 2;
  const ox = dx * largura; const oy = dy * altura;
  for (let y = 0; y < altura; y++) {
    const sy = cy + escala * (y - cy) + oy;
    const y0 = Math.floor(sy); const fy = sy - y0;
    for (let x = 0; x < largura; x++) {
      const i = (y * largura + x) * 3;
      const sx = cx + escala * (x - cx) + ox;
      const x0 = Math.floor(sx); const fx = sx - x0;
      if (x0 < 0 || y0 < 0 || x0 >= largura - 1 || y0 >= altura - 1) {
        saida[i] = o[i]; saida[i + 1] = o[i + 1]; saida[i + 2] = o[i + 2];
        continue;
      }
      const a = (y0 * largura + x0) * 3; const b = a + 3;
      const c = a + largura * 3; const d = c + 3;
      for (let k = 0; k < 3; k++) {
        saida[i + k] = Math.round((g[a + k] * (1 - fx) + g[b + k] * fx) * (1 - fy) + (g[c + k] * (1 - fx) + g[d + k] * fx) * fy);
      }
    }
  }
  return sharp(saida, { raw: { width: largura, height: altura, channels: 3 } }).png().toBuffer();
}

// Mede, desfaz o desvio e diz se a gerada e confiavel.
async function alinharGerada({ original, gerado, mascara, largura, altura }) {
  const medida = await estimarAlinhamento(original, gerado, mascara, largura, altura);
  const parado = Math.abs(medida.escala - 1) < 1e-6 && medida.dx === 0 && medida.dy === 0;
  const png = parado
    ? await sharp(gerado).resize(largura, altura, { fit: 'fill' }).removeAlpha().png().toBuffer()
    : await aplicarAlinhamento(original, gerado, medida, largura, altura);
  return { png, ...medida, confiavel: medida.correlacao >= CORRELACAO_MINIMA };
}

module.exports = { alinharGerada, estimarAlinhamento, aplicarAlinhamento, CORRELACAO_MINIMA };
