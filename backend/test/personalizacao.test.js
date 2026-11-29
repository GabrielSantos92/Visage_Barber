// Visagismo personalizado (estilo, barba, cor do cabelo) e a regra de nao gerar
// a simulacao quando o visagismo nao se aplica a foto. As IAs sao simuladas.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { once } = require('node:events');
const express = require('express');
const {
  normalizarPreferencias, partesEditaveis, ESTILOS, BARBAS, BARBAS_APARADAS, CORES, EDICAO,
} = require('../src/services/personalizacao');
const {
  montarPromptAnalise, montarPromptEdicao, visagismoAplicavel, SCHEMA_VISAGISMO, PROMPT_ANALISE,
} = require('../src/services/gemini');

const ANALISE = {
  recommendations: {
    hair: [{ style: 'Degradê baixo', style_en: 'low fade', length: 'short', volume: 'low', texture: 'textured', fade: 'low fade', finish: 'matte' }],
    beard: [{ style: 'Barba por fazer', style_en: 'stubble', length: 'short', shape: 'natural', outline: 'soft', finish: 'matte' }],
  },
};

test('preferencias: guarda so as escolhas feitas; sem escolhas e null', () => {
  for (const vazio of [undefined, null, '', {}, { estilo: '', barba: null, cor_cabelo: undefined }]) {
    assert.equal(normalizarPreferencias(vazio), null, JSON.stringify(vazio));
  }
  assert.deepEqual(
    normalizarPreferencias({ estilo: 'formal', barba: 'sem', cor_cabelo: 'loiro', observacoes: 'ignorado' }),
    { estilo: 'formal', barba: 'sem', cor_cabelo: 'loiro' },
  );
  assert.deepEqual(normalizarPreferencias({ cor_cabelo: 'platinado' }), { cor_cabelo: 'platinado' });
});

test('preferencias: opcao fora da lista e erro 400, nunca ignorada', () => {
  const invalidas = [
    { estilo: 'careca' }, { barba: 'SEM' }, { cor_cabelo: 'azul' }, { estilo: ['formal'] },
    { estilo: 'toString' }, { cor_cabelo: '__proto__' }, 'formal', [1],
  ];
  for (const entrada of invalidas) {
    assert.throws(() => normalizarPreferencias(entrada),
      (e) => e.status === 400 && e.code === 'PREFERENCIA_INVALIDA', JSON.stringify(entrada));
  }
});

test('preferencias: manter corte e barba sem mudar a cor nao deixa nada para simular', () => {
  assert.throws(() => normalizarPreferencias({ estilo: 'manter', barba: 'manter' }), /ao menos uma mudança/);
  assert.deepEqual(
    normalizarPreferencias({ estilo: 'manter', barba: 'manter', cor_cabelo: 'loiro' }),
    { estilo: 'manter', barba: 'manter', cor_cabelo: 'loiro' },
  );
});

test('prompt da analise: sem personalizacao e o mesmo; com ela, acrescenta so o que foi pedido', () => {
  assert.equal(montarPromptAnalise(), PROMPT_ANALISE);
  assert.equal(montarPromptAnalise(null), PROMPT_ANALISE);
  assert.doesNotMatch(PROMPT_ANALISE, /PERSONALIZAÇÃO/);

  const p = montarPromptAnalise({ estilo: 'formal', barba: 'sem', cor_cabelo: 'loiro' });
  assert.ok(p.startsWith(PROMPT_ANALISE));
  assert.match(p, /- Estilo: Formal: transmitir seriedade/);
  assert.match(p, /- Barba: Sem barba: o cliente NÃO quer barba/);
  assert.match(p, /o cliente quer o cabelo loiro/);
  assert.match(p, /Preencha "personalizacao"/);

  const soCor = montarPromptAnalise({ cor_cabelo: 'ruivo' });
  assert.match(soCor, /o cliente quer o cabelo ruivo/);
  assert.doesNotMatch(soCor, /- Estilo:|- Barba:/);
});

test('analise: pede o campo aplicavel (falso so para rosto claramente feminino)', () => {
  assert.equal(SCHEMA_VISAGISMO.properties.aplicavel.type, 'boolean');
  assert.ok(SCHEMA_VISAGISMO.required.includes('aplicavel'));
  assert.ok(!SCHEMA_VISAGISMO.required.includes('personalizacao'));
  assert.match(PROMPT_ANALISE, /"aplicavel" com false\s+somente se a foto mostrar claramente um rosto feminino/);
  assert.match(PROMPT_ANALISE, /inclusive na dúvida, preencha "aplicavel" com true/);
});

test('prompt da edicao sem personalizacao: igual ao de antes', () => {
  const p = montarPromptEdicao(ANALISE);
  assert.ok(p.startsWith('EDIT ONLY HAIR AND BEARD. PRESERVE THE ORIGINAL FACE AND IDENTITY.'));
  assert.deepEqual(p.split('\n').slice(-4), [
    'Recommended hairstyle: low fade',
    'Hair attributes: length: short, volume: low, texture: textured, fade: low fade, finish: matte',
    'Recommended beard: stubble',
    'Beard attributes: length: short, shape: natural, outline: soft, finish: matte',
  ]);
  assert.doesNotMatch(p, /Hair color|Facial hair|Hairstyle: keep/);
});

test('sem barba: remove barba e bigode, mesmo que a IA tenha sugerido uma barba', () => {
  const p = montarPromptEdicao(ANALISE, { estilo: 'formal', barba: 'sem' });
  assert.match(p, /Recommended hairstyle: low fade/);
  assert.match(p, /Facial hair: remove the beard and mustache completely/);
  assert.match(p, /keeping the original jawline, chin and lip contours/);
  assert.doesNotMatch(p, /Recommended beard/);
});

test('manter a barba: pede a barba como esta e nao usa a sugestao da IA', () => {
  const p = montarPromptEdicao(ANALISE, { barba: 'manter' });
  assert.match(p, /Facial hair: keep the existing beard and mustache exactly as they are/);
  assert.doesNotMatch(p, /Recommended beard|remove the beard/);
});

test('so barba, so bigode, barba e bigode e cavanhaque: estilo fixo do cliente, comprimento e acabamento da IA', () => {
  const esperado = {
    so_barba: /WITHOUT a mustache\. Shave the upper lip completely/,
    so_bigode: /mustache ONLY\. Shave the cheeks, jawline, chin and neck completely/,
    barba_bigode: /beard connected to a mustache/,
    cavanhaque: /chin goatee ONLY, without a mustache/,
  };
  assert.deepEqual(Object.keys(esperado).sort(), [...BARBAS_APARADAS].sort());
  for (const barba of BARBAS_APARADAS) {
    const p = montarPromptEdicao(ANALISE, { barba });
    assert.match(p, esperado[barba], barba);
    assert.match(p, /only where (facial hair|it) already grows/, barba);
    assert.match(p, /Beard attributes: length: short, finish: matte/, barba);
    // O formato sugerido pela IA (stubble, shape natural) nao entra
    assert.doesNotMatch(p, /Recommended beard|shape: natural|keep the existing beard/, barba);
    assert.ok(p.includes(EDICAO[barba]), barba);
  }
  // Sem recomendacao de barba aplicavel, fica so a linha fixa
  const semIA = { recommendations: { hair: ANALISE.recommendations.hair, beard: [{ style: 'Não aplicável', style_en: 'not applicable', length: 'n/a' }] } };
  const p = montarPromptEdicao(semIA, { barba: 'cavanhaque' });
  assert.match(p, /chin goatee ONLY, without a mustache/);
  assert.doesNotMatch(p, /Beard attributes/);
});

test('so barba, so bigode, barba e bigode e cavanhaque: analise recebe o estilo e o aviso dos pelos que ja crescem', () => {
  const nomes = { so_barba: 'Barba sem bigode', so_bigode: 'Bigode', barba_bigode: 'Barba e bigode', cavanhaque: 'Cavanhaque sem bigode' };
  for (const barba of BARBAS_APARADAS) {
    const p = montarPromptAnalise({ barba });
    assert.ok(p.includes(`style "${nomes[barba]}"`), barba);
    assert.match(p, /só mostra pelos onde eles já crescem na foto/, barba);
  }
  for (const barba of ['sem', 'manter']) assert.doesNotMatch(montarPromptAnalise({ barba }), /já crescem na foto/);
  assert.deepEqual(normalizarPreferencias({ barba: 'so_bigode', cor_cabelo: 'loiro' }), { barba: 'so_bigode', cor_cabelo: 'loiro' });
});

test('cor do cabelo com os novos estilos de barba: os pelos que ficam mantem a cor original', () => {
  const casos = {
    so_barba: 'eyebrows, eyelashes, beard and skin tone',
    so_bigode: 'eyebrows, eyelashes, mustache and skin tone',
    barba_bigode: 'eyebrows, eyelashes, beard, mustache and skin tone',
    cavanhaque: 'eyebrows, eyelashes, goatee and skin tone',
  };
  for (const [barba, texto] of Object.entries(casos)) {
    assert.ok(montarPromptEdicao(ANALISE, { barba, cor_cabelo: 'loiro' }).includes(`Keep the ${texto} in their original colors`), barba);
  }
});

test('cor do cabelo: texto fixo da cor pedida, sobrancelhas e barba na cor original', () => {
  const p = montarPromptEdicao(ANALISE, { cor_cabelo: 'loiro' });
  assert.match(p, /Hair color: give the scalp hair a natural-looking golden blonde color/);
  assert.match(p, /Keep the eyebrows, eyelashes, beard and skin tone in their original colors/);
  assert.match(p, /Recommended beard: stubble/);

  const semBarba = montarPromptEdicao(ANALISE, { cor_cabelo: 'platinado', barba: 'sem' });
  assert.match(semBarba, /platinum blonde/);
  assert.match(semBarba, /Keep the eyebrows, eyelashes and skin tone in their original colors/);

  for (const cor of Object.keys(CORES)) {
    assert.match(montarPromptEdicao(ANALISE, { cor_cabelo: cor }), new RegExp(`Hair color: give the scalp hair ${CORES[cor].en}`));
  }
});

test('manter o corte: nao pede corte novo, so a cor', () => {
  const p = montarPromptEdicao(ANALISE, { estilo: 'manter', cor_cabelo: 'luzes' });
  assert.match(p, /Hairstyle: keep the current haircut exactly as it is/);
  assert.match(p, /subtle blonde highlights/);
  assert.doesNotMatch(p, /Recommended hairstyle|Hair attributes/);
});

test('recomendacao "Não aplicável" fica fora do prompt da edicao', () => {
  const barbaNA = { recommendations: { hair: ANALISE.recommendations.hair, beard: [{ style: 'Não aplicável', style_en: 'not applicable', length: 'n/a' }] } };
  const p = montarPromptEdicao(barbaNA);
  assert.match(p, /Recommended hairstyle: low fade/);
  assert.doesNotMatch(p, /Recommended beard|Beard attributes|not applicable/);
});

test('aplicabilidade: nao gera quando a analise diz que nao se aplica ou nao ha o que aplicar', () => {
  assert.equal(visagismoAplicavel(ANALISE), true);
  assert.equal(visagismoAplicavel({ ...ANALISE, aplicavel: true }), true);
  assert.equal(visagismoAplicavel({ ...ANALISE, aplicavel: false }), false);
  // Barba nao aplicavel, cabelo sim: gera so o cabelo
  assert.equal(visagismoAplicavel({ recommendations: { hair: ANALISE.recommendations.hair, beard: [{ style: 'Não aplicável' }] } }), true);
  // Nada a aplicar
  for (const nome of ['Não aplicável', 'Nao aplicavel', 'N/A', 'not applicable', 'none']) {
    assert.equal(visagismoAplicavel({ recommendations: { hair: [{ style: nome }], beard: [{ style: nome }] } }), false, nome);
  }
  assert.equal(visagismoAplicavel({}), false);
});

test('mascara: libera para edicao so o que vai mudar', () => {
  assert.deepEqual(partesEditaveis(null), ['hair', 'beard', 'mustache']);
  assert.deepEqual(partesEditaveis({ estilo: 'formal', cor_cabelo: 'loiro', barba: 'sem' }), ['hair', 'beard', 'mustache']);
  assert.deepEqual(partesEditaveis({ barba: 'manter' }), ['hair']);
  assert.deepEqual(partesEditaveis({ estilo: 'manter', barba: 'sem' }), ['beard', 'mustache']);
  assert.deepEqual(partesEditaveis({ estilo: 'manter', cor_cabelo: 'loiro', barba: 'manter' }), ['hair']);
  for (const barba of BARBAS_APARADAS) {
    assert.deepEqual(partesEditaveis({ barba }), ['hair', 'beard', 'mustache'], barba);
    assert.deepEqual(partesEditaveis({ estilo: 'manter', barba }), ['beard', 'mustache'], barba);
  }
});

test('opcoes: todo estilo, barba e cor tem texto para a analise', () => {
  for (const tabela of [ESTILOS, BARBAS]) for (const texto of Object.values(tabela)) assert.ok(texto.length > 20);
  for (const cor of Object.values(CORES)) assert.ok(cor.pt && cor.en);
});

// ---------------------------------------------------------------
// Rotas, com IA, segmentacao e consentimento simulados
// ---------------------------------------------------------------

async function comRota({ gemini = {}, imagem = {}, alinhamento = null, cota = async () => ({ ok: true }) }, fn) {
  const k = {
    alinhamento: require.resolve('../src/services/alinhamento'),
    gemini: require.resolve('../src/services/gemini'),
    imagem: require.resolve('../src/services/imagem'),
    privacidade: require.resolve('../src/routes/privacidade'),
    cota: require.resolve('../src/services/cotaVisagismo'),
    rota: require.resolve('../src/routes/visagismo'),
  };
  const anteriores = Object.fromEntries(Object.entries(k).map(([n, c]) => [n, require.cache[c]]));
  const reais = { gemini: require(k.gemini), imagem: require(k.imagem) };
  const falso = (c, exports) => { require.cache[c] = { id: c, filename: c, loaded: true, exports }; };
  falso(k.gemini, { ...reais.gemini, ...gemini });
  falso(k.imagem, { ...reais.imagem, ...imagem });
  falso(k.privacidade, { protegerVisagismo: (req, _res, next) => { req.usuario = { id: 'usuario-teste' }; next(); } });
  falso(k.cota, { cotaVisagismo: { consumir: cota } });
  // Sem alinhamento simulado, a gerada passa como veio (as imagens falsas nao sao PNG)
  falso(k.alinhamento, alinhamento ?? {
    alinharGerada: async ({ gerado }) => ({ png: gerado, escala: 1, dx: 0, dy: 0, correlacao: 1, semAlinhar: 1, confiavel: true }),
  });
  delete require.cache[k.rota];

  const app = express();
  app.use(express.json());
  app.use('/api/visagismo', require(k.rota));
  const servidor = app.listen(0);
  await once(servidor, 'listening');
  const post = async (caminho, corpo) => {
    const r = await fetch(`http://127.0.0.1:${servidor.address().port}/api/visagismo${caminho}`, {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo),
    });
    return { status: r.status, corpo: await r.json() };
  };
  try {
    await fn(post);
  } finally {
    servidor.close();
    for (const [n, c] of Object.entries(k)) {
      if (anteriores[n]) require.cache[c] = anteriores[n]; else delete require.cache[c];
    }
  }
}

const respostaDaIA = (extra = {}) => ({
  face_shape: 'oval',
  face_analysis: { proportions: 'p', forehead: 'f', jawline: 'j', cheekbones: 'c' },
  ...ANALISE,
  aplicavel: true,
  personalizacao: 'Corte social alinhado e rosto barbeado.',
  ...extra,
});

test('rota /analisar: envia as preferencias validadas a IA e devolve o pedido junto', async () => {
  const chamadas = [];
  await comRota({ gemini: { analisarVisagismo: async (img, pref) => { chamadas.push([img, pref]); return respostaDaIA(); } } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc', preferencias: { estilo: 'formal', barba: 'sem', cor_cabelo: '' } });
    assert.equal(r.status, 200);
    assert.deepEqual(chamadas, [['abc', { estilo: 'formal', barba: 'sem' }]]);
    assert.deepEqual(r.corpo.preferencias, { estilo: 'formal', barba: 'sem' });
    assert.equal(r.corpo.personalizacao, 'Corte social alinhado e rosto barbeado.');
    assert.equal(r.corpo.aplicavel, true);
    assert.equal(r.corpo.corte_principal.nome, 'Degradê baixo');
  });
});

test('rota /analisar: sem personalizacao a resposta nao traz pedido nem texto de personalizacao', async () => {
  const chamadas = [];
  await comRota({ gemini: { analisarVisagismo: async (img, pref) => { chamadas.push(pref); return respostaDaIA(); } } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc' });
    assert.equal(r.status, 200);
    assert.deepEqual(chamadas, [null]);
    assert.ok(!('preferencias' in r.corpo));
    assert.ok(!('personalizacao' in r.corpo));
    assert.equal(r.corpo.aplicavel, true);
  });
});

test('rota /analisar: devolve aplicavel=false quando a IA diz que nao se aplica', async () => {
  await comRota({ gemini: { analisarVisagismo: async () => respostaDaIA({ aplicavel: false }) } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc' });
    assert.equal(r.status, 200);
    assert.equal(r.corpo.aplicavel, false);
  });
});

test('rota /analisar: opcao invalida e recusada antes de chamar a IA', async () => {
  let chamou = false;
  await comRota({ gemini: { analisarVisagismo: async () => { chamou = true; return respostaDaIA(); } } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc', preferencias: { cor_cabelo: 'verde' } });
    assert.equal(r.status, 400);
    assert.equal(r.corpo.code, 'PREFERENCIA_INVALIDA');
    assert.equal(chamou, false);
  });
});

// Simula o pipeline da imagem e registra o que cada etapa recebeu
function pipelineFalso() {
  const registro = { prompts: [], partes: [], alinhou: 0, montou: [] };
  return {
    registro,
    gemini: { editarCabeloBarba: async (_png, prompt) => { registro.prompts.push(prompt); return Buffer.from('gerada'); } },
    imagem: {
      alinharFoto: async () => { registro.alinhou++; return { png: Buffer.from('png'), largura: 4, altura: 4 }; },
      mascaraCabeloBarba: async (img, _l, _a, partes) => {
        registro.partes.push([String(img), ...partes]);
        if (registro.falharSegmentacao) throw new Error('segmentacao fora do ar');
        return Buffer.from(`mascara ${partes}`);
      },
      montarMascara: async (args) => { registro.montou.push(args); return Buffer.from('mascara final'); },
      compor: async (_o, _g, mascara) => { registro.compostaCom = String(mascara); return Buffer.from('final'); },
    },
  };
}

test('rota /imagem-referencia: nao gera nada quando o visagismo nao se aplica', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, aplicavel: false } });
    assert.equal(r.status, 422);
    assert.equal(r.corpo.code, 'VISAGISMO_NAO_APLICAVEL');
  });
  assert.deepEqual(registro, { prompts: [], partes: [], alinhou: 0, montou: [] });
});

test('rota /imagem-referencia: segue o pedido no prompt e na mascara', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const analise = { ...ANALISE, aplicavel: true, preferencias: { barba: 'manter', cor_cabelo: 'loiro' } };
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise });
    assert.equal(r.status, 200);
    assert.equal(r.corpo.base64, Buffer.from('final').toString('base64'));
    assert.equal(r.corpo.mascara_aplicada, true);
  });
  // Barba mantida: a mascara so libera o cabelo, a barba vem da foto original.
  // Cabelo da original (uma chamada so, ja e so cabelo) e da gerada.
  assert.deepEqual(registro.partes, [['png', 'hair'], ['gerada', 'hair']]);
  assert.equal(String(registro.montou[0].antes), 'mascara hair');
  assert.equal(String(registro.montou[0].cabeloAntes), 'mascara hair');
  assert.equal(String(registro.montou[0].cabeloDepois), 'mascara hair');
  assert.equal(registro.compostaCom, 'mascara final');
  assert.match(registro.prompts[0], /golden blonde/);
  assert.match(registro.prompts[0], /keep the existing beard and mustache exactly as they are/);
});

test('rota /imagem-referencia: sem personalizacao, mascara e prompt de sempre', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 200);
  });
  // A mascara de sempre (cabelo + barba juntos) + cabelo da original + cabelo da gerada
  assert.deepEqual(registro.partes, [['png', 'hair', 'beard', 'mustache'], ['png', 'hair'], ['gerada', 'hair']]);
  assert.equal(String(registro.montou[0].antes), 'mascara hair,beard,mustache');
  assert.equal(String(registro.montou[0].cabeloAntes), 'mascara hair');
  assert.equal(registro.prompts[0], montarPromptEdicao(ANALISE));
});

test('rota /imagem-referencia: so barba (corte mantido) nao segmenta cabelo nenhum', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, preferencias: { estilo: 'manter', barba: 'sem' } } });
    assert.equal(r.status, 200);
  });
  assert.deepEqual(registro.partes, [['png', 'beard', 'mustache']]);
  assert.equal(registro.montou[0].cabeloAntes, null);
  assert.equal(registro.montou[0].cabeloDepois, null);
});

test('rota /imagem-referencia: segmentacao fora do ar entrega a imagem e avisa que a garantia caiu', async () => {
  const { registro, imagem } = pipelineFalso();
  registro.falharSegmentacao = true;
  const png = await require('sharp')({ create: { width: 4, height: 4, channels: 3, background: '#888' } }).png().toBuffer();
  const gemini = { editarCabeloBarba: async () => png };
  await comRota({ gemini, imagem: { ...imagem, montarMascara: async (a) => { registro.montou.push(a); return null; } } }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 200);
    assert.equal(r.corpo.mascara_aplicada, false);
  });
  // Sem a mascara de antes, nao segmenta a gerada nem compoe
  assert.equal(registro.partes.length, 2);
  assert.ok(registro.partes.every(p => p[0] === 'png'));
  assert.equal(registro.montou[0].antes, null);
  assert.equal(registro.compostaCom, undefined);
});

test('rota /imagem-referencia: compoe com a gerada ja alinhada a original', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  let composta = null;
  const alinhamento = {
    alinharGerada: async ({ gerado, mascara }) => {
      registro.alinhadaCom = String(mascara);
      return { png: Buffer.from(`alinhada ${gerado}`), escala: 1.04, dx: 0.01, dy: -0.02, correlacao: 0.8, semAlinhar: 0.3, confiavel: true };
    },
  };
  const compor = async (_o, g) => { composta = String(g); return Buffer.from('final'); };
  await comRota({ gemini, alinhamento, imagem: { ...imagem, compor } }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 200);
  });
  // Mede fora da mascara de antes; cabelo novo, mascara e composicao usam a alinhada
  assert.equal(registro.alinhadaCom, 'mascara hair,beard,mustache');
  assert.equal(composta, 'alinhada gerada');
  assert.equal(String(registro.montou[0].gerado), 'alinhada gerada');
  assert.equal(registro.prompts.length, 1);
});

test('rota /imagem-referencia: gerada que nao bate com o rosto e refeita uma vez', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  const respostas = [false, true];
  const alinhamento = {
    alinharGerada: async ({ gerado }) => ({ png: gerado, escala: 1, dx: 0, dy: 0, correlacao: 0.5, semAlinhar: 0.5, confiavel: respostas.shift() }),
  };
  await comRota({ gemini, imagem, alinhamento }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 200);
  });
  assert.equal(registro.prompts.length, 2);
  assert.equal(registro.prompts[0], registro.prompts[1]);
});

test('rota /imagem-referencia: duas geradas que nao batem com o rosto nao chegam ao cliente', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  const alinhamento = {
    alinharGerada: async ({ gerado }) => ({ png: gerado, escala: 1, dx: 0, dy: 0, correlacao: 0.1, semAlinhar: 0.1, confiavel: false }),
  };
  await comRota({ gemini, imagem, alinhamento }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 502);
    assert.equal(r.corpo.code, 'SIMULACAO_INCONSISTENTE');
    assert.equal(r.corpo.base64, undefined);
  });
  assert.equal(registro.prompts.length, 2);
  assert.equal(registro.compostaCom, undefined);
});

test('rota /imagem-referencia: erro no alinhamento nao derruba a simulacao', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  const alinhamento = { alinharGerada: async () => { throw new Error('quebrou'); } };
  await comRota({ gemini, imagem, alinhamento }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: ANALISE });
    assert.equal(r.status, 200);
  });
  assert.equal(String(registro.montou[0].gerado), 'gerada');
  assert.equal(registro.prompts.length, 1);
});

test('rota /imagem-referencia: pedido adulterado e recusado', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, preferencias: { estilo: 'make me younger' } } });
    assert.equal(r.status, 400);
    assert.equal(r.corpo.code, 'PREFERENCIA_INVALIDA');
  });
  assert.equal(registro.prompts.length, 0);
});

test('prompt da analise: recomendacao principal realista (barba que cresce, comprimento que existe)', () => {
  assert.match(PROMPT_ANALISE, /REALISMO DA RECOMENDAÇÃO PRINCIPAL/);
  assert.match(PROMPT_ANALISE, /respeite a densidade e o padrão de crescimento que você descreveu em\s+beard_analysis/);
  assert.match(PROMPT_ANALISE, /a barbearia corta, não faz crescer/);
  assert.match(PROMPT_ANALISE, /prefira uma evolução do visual atual/);
});

test('analise via Replicate: pede raciocinio curto (thinking_level low) ao modelo', async () => {
  const { analisarVisagismo } = require('../src/services/gemini');
  const chaveGoogle = process.env.GEMINI_API_KEY;
  delete process.env.GEMINI_API_KEY;
  const fetchReal = globalThis.fetch;
  const corpos = [];
  globalThis.fetch = async (_url, opcoes) => {
    corpos.push(JSON.parse(opcoes.body));
    return new Response(JSON.stringify({ status: 'succeeded', output: [JSON.stringify(respostaDaIA())] }), { status: 201 });
  };
  try {
    await analisarVisagismo('/9j/abc');
  } finally {
    globalThis.fetch = fetchReal;
    if (chaveGoogle !== undefined) process.env.GEMINI_API_KEY = chaveGoogle;
  }
  assert.equal(corpos.length, 1);
  assert.equal(corpos[0].input.thinking_level, 'low');
  assert.equal(corpos[0].input.temperature, 0.4);
});

test('rota /analisar: tracos com o rotulo de cada parte do rosto, uma por linha', async () => {
  const rosto = { proportions: 'Rosto alongado.', forehead: ' Média a alta. ', jawline: 'Estreita.', cheekbones: '' };
  await comRota({ gemini: { analisarVisagismo: async () => respostaDaIA({ face_analysis: rosto }) } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc' });
    assert.equal(r.status, 200);
    assert.equal(r.corpo.tracos, 'Proporções: Rosto alongado.\nTesta: Média a alta.\nMandíbula: Estreita.');
    assert.deepEqual(r.corpo.face_analysis, rosto);
  });
});

// ---------------------------------------------------------------
// Limite de uso (services/cotaVisagismo.js): conferido depois das validacoes
// e antes de qualquer chamada paga
// ---------------------------------------------------------------

const COTA_ESGOTADA = {
  ok: false, status: 429, code: 'COTA_VISAGISMO_USUARIO',
  error: 'Você atingiu o limite de 10 análises por foto por dia. Tente novamente amanhã, a partir das 09:00.',
};

test('rota /analisar: com a cota esgotada responde 429 e nao chama a IA', async () => {
  let chamou = false;
  const pedidos = [];
  const cota = async (userId, tipo) => { pedidos.push([userId, tipo]); return COTA_ESGOTADA; };
  await comRota({ cota, gemini: { analisarVisagismo: async () => { chamou = true; return respostaDaIA(); } } }, async (post) => {
    const r = await post('/analisar', { imagem_base64: 'abc' });
    assert.equal(r.status, 429);
    assert.deepEqual(r.corpo, { error: COTA_ESGOTADA.error, code: 'COTA_VISAGISMO_USUARIO' });
  });
  assert.equal(chamou, false);
  assert.deepEqual(pedidos, [['usuario-teste', 'analise']]);
});

test('rota /analisar: pedido invalido nao gasta a cota', async () => {
  const pedidos = [];
  const cota = async (...a) => { pedidos.push(a); return { ok: true }; };
  await comRota({ cota, gemini: { analisarVisagismo: async () => respostaDaIA() } }, async (post) => {
    assert.equal((await post('/analisar', {})).status, 400);
    assert.equal((await post('/analisar', { imagem_base64: 'abc', preferencias: { cor_cabelo: 'verde' } })).status, 400);
  });
  assert.deepEqual(pedidos, []);
});

test('rota /imagem-referencia: com a cota esgotada nao segmenta nem gera; nao aplicavel nao gasta a cota', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  const pedidos = [];
  const cota = async (userId, tipo) => { pedidos.push([userId, tipo]); return { ...COTA_ESGOTADA, code: 'COTA_VISAGISMO_TOTAL' }; };
  await comRota({ cota, gemini, imagem }, async (post) => {
    const nao = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, aplicavel: false } });
    assert.equal(nao.status, 422);
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, aplicavel: true } });
    assert.equal(r.status, 429);
    assert.equal(r.corpo.code, 'COTA_VISAGISMO_TOTAL');
  });
  assert.deepEqual(pedidos, [['usuario-teste', 'imagem']]);
  assert.deepEqual([registro.prompts, registro.partes, registro.montou], [[], [], []]);
});

test('rota /imagem-referencia: dentro da cota gera normalmente', async () => {
  const { registro, gemini, imagem } = pipelineFalso();
  await comRota({ gemini, imagem }, async (post) => {
    const r = await post('/imagem-referencia', { imagem_base64: 'abc', analise: { ...ANALISE, aplicavel: true } });
    assert.equal(r.status, 200);
  });
  assert.equal(registro.prompts.length, 1);
});
