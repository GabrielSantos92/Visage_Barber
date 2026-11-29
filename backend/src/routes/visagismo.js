// Rotas do visagismo. A logica de IA fica em services/gemini.js e o tratamento
// de pixels em services/imagem.js — aqui so orquestramos.
//
//   FOTO DO USUARIO (+ personalizacao opcional: estilo, barba, cor do cabelo)
//        v
//   Gemini Flash          ETAPA 1: analisa e recomenda (JSON estruturado)
//        v
//   VISAGISM JSON
//        v
//   recomendacao principal de cabelo + barba
//        v
//   Nano Banana Pro       ETAPA 2: edita a foto original
//        v
//   mascara + composicao  garante que so cabelo e barba mudaram
//        v
//   RESULTADO

const express = require('express');
const sharp = require('sharp');
const router = express.Router();

const { analisarVisagismo, montarPromptEdicao, editarCabeloBarba, visagismoAplicavel } = require('../services/gemini');
const { alinharFoto, mascaraCabeloBarba, montarMascara, compor } = require('../services/imagem');
const { alinharGerada } = require('../services/alinhamento');
const { protegerVisagismo } = require('./privacidade');
const { analiseEmPtBR } = require('../services/nomesCortes');
const { normalizarPreferencias, partesEditaveis } = require('../services/personalizacao');
const { cotaVisagismo } = require('../services/cotaVisagismo');

// LGPD: nenhuma foto chega aos servicos de IA sem login e consentimento vigente
// do titular para esta finalidade (ver services/consentimento.js).
router.use(protegerVisagismo);

// Custo: cada chamada as IAs conta no limite do usuario e no total do dia
// (services/cotaVisagismo.js). Conferido depois das validacoes, para pedido
// invalido nao gastar a cota, e antes de qualquer chamada paga.
async function dentroDaCota(req, res, tipo) {
  const cota = await cotaVisagismo.consumir(req.usuario?.id, tipo);
  if (cota.ok) return true;
  res.status(cota.status).json({ error: cota.error, code: cota.code });
  return false;
}

// Cada parte do rosto com o seu rotulo, uma por linha. Sem rotulo, os textos da
// IA ("Média a alta, com linha capilar...") nao diziam de que parte falavam. O
// app mostra uma por linha; o site junta as linhas, e os rotulos ainda separam.
const PARTES_DO_ROSTO = [
  ['proportions', 'Proporções'],
  ['forehead', 'Testa'],
  ['jawline', 'Mandíbula'],
  ['cheekbones', 'Maçãs do rosto'],
];

function tracosDoRosto(rosto) {
  return PARTES_DO_ROSTO
    .map(([campo, rotulo]) => [rotulo, String(rosto?.[campo] ?? '').trim()])
    .filter(([, texto]) => texto)
    .map(([rotulo, texto]) => `${rotulo}: ${texto}`)
    .join('\n');
}

// As telas de resultado (web e mobile) ja consomem o formato antigo. A analise
// passou a devolver o schema novo, entao devolvemos os dois: o novo como fonte
// de verdade e o antigo derivado dele, para nao quebrar o que ja funciona.
// `aplicavel` diz as telas se a simulacao deve ser gerada; `preferencias` volta
// junto para a geracao da imagem seguir o pedido e o historico mostra-lo.
function comCompatibilidade(analise, preferencias = null) {
  const cabelos = analise.recommendations?.hair ?? [];
  const barbas = analise.recommendations?.beard ?? [];
  const cabelo = cabelos[0] ?? {};
  const barba = barbas[0] ?? {};
  const rosto = analise.face_analysis ?? {};

  return {
    ...analise,
    aplicavel: visagismoAplicavel(analise),
    preferencias: preferencias ?? undefined,
    personalizacao: preferencias ? analise.personalizacao : undefined,
    formato_rosto: analise.face_shape,
    tracos: tracosDoRosto(rosto),
    corte_principal: {
      nome: cabelo.style,
      descricao: cabelo.description,
      caracteristicas: cabelo.caracteristicas ?? [],
      nome_en: cabelo.style_en,
    },
    cortes_alternativos: cabelos.slice(1).map(c => c.style).filter(Boolean),
    barba: {
      estilo: barba.style,
      motivo: barba.reason,
      estilo_en: barba.style_en,
    },
  };
}

// Aceita a analise inteira (novo) ou os campos soltos (frontends antigos).
function analiseDoCorpo(corpo) {
  if (corpo.analise?.recommendations) return corpo.analise;

  return {
    face_shape: corpo.formato_rosto,
    recommendations: {
      hair: corpo.corte || corpo.corte_en ? [{ style: corpo.corte, style_en: corpo.corte_en }] : [],
      beard: corpo.barba || corpo.barba_en ? [{ style: corpo.barba, style_en: corpo.barba_en }] : [],
    },
  };
}

// ETAPA 1 — so analise, nenhuma imagem gerada aqui.
router.post('/analisar', async (req, res) => {
  try {
    const { imagem_base64 } = req.body;
    if (!imagem_base64) {
      return res.status(400).json({ error: 'imagem_base64 é obrigatório.' });
    }
    // Personalizacao opcional; opcao invalida vira 400 antes de chamar a IA
    const preferencias = normalizarPreferencias(req.body.preferencias);
    if (!(await dentroDaCota(req, res, 'analise'))) return;

    // Nomes de corte e barba em pt-BR mesmo se o modelo responder em ingles
    // (os campos "_en", usados na geracao da imagem, nao sao tocados)
    const analise = analiseEmPtBR(await analisarVisagismo(imagem_base64, preferencias));
    console.log('[visagismo] analise:', analise.face_shape, '->', analise.recommendations?.hair?.[0]?.style,
      '| aplicavel:', visagismoAplicavel(analise), '| personalizada:', Boolean(preferencias));
    return res.json(comCompatibilidade(analise, preferencias));
  } catch (err) {
    if (err.code === 'PREFERENCIA_INVALIDA') return res.status(400).json({ error: err.message, code: err.code });
    console.error('[visagismo] erro analisar:', err.message);
    return res.status(502).json({ error: err.message ?? 'Erro ao analisar a imagem.' });
  }
});

// ETAPA 2 — edita a foto original com o que a etapa 1 recomendou.
router.post('/imagem-referencia', async (req, res) => {
  try {
    const { imagem_base64 } = req.body;
    if (!imagem_base64) {
      return res.status(400).json({ error: 'imagem_base64 é obrigatório para editar a foto.' });
    }

    const analise = analiseDoCorpo(req.body);
    const preferencias = normalizarPreferencias(analise.preferencias);
    // As telas ja nao pedem a imagem nesse caso; aqui a regra vale para qualquer cliente
    if (!visagismoAplicavel(analise)) {
      return res.status(422).json({ error: 'A simulação não se aplica a esta foto.', code: 'VISAGISMO_NAO_APLICAVEL' });
    }
    const prompt = montarPromptEdicao(analise, preferencias);
    const original = await alinharFoto(Buffer.from(imagem_base64, 'base64'));
    const { largura, altura } = original;
    // A segmentacao e a geracao abaixo sao pagas; alinhar a foto nao e
    if (!(await dentroDaCota(req, res, 'imagem'))) return;

    // A mascara e o que impede a IA de refazer o rosto. Se a segmentacao falhar
    // ainda entregamos a imagem, mas avisamos na resposta que a garantia caiu.
    const segmentar = (imagem, partes) => mascaraCabeloBarba(imagem, largura, altura, partes)
      .catch((e) => { console.error(`[visagismo] falha ao segmentar ${partes}:`, e.message); return null; });
    const partes = partesEditaveis(preferencias);
    const editaCabelo = partes.includes('hair');
    const soCabelo = editaCabelo && partes.length === 1;

    // A segmentacao da original nao depende da imagem gerada: roda junto com ela.
    // `antes` e a mascara de sempre (cabelo + barba numa chamada so); o cabelo
    // sozinho serve para achar os fios antigos (services/imagem.js, montarMascara).
    const [antes, cabeloAntesSeparado, geradoBruto] = await Promise.all([
      segmentar(original.png, partes),
      editaCabelo && !soCabelo ? segmentar(original.png, ['hair']) : null,
      editarCabeloBarba(original.png, prompt),
    ]);
    const cabeloAntes = soCabelo ? antes : cabeloAntesSeparado;

    // A IA as vezes devolve o rosto deslocado ou maior: alinhamos com a
    // original antes de compor. Se nem alinhada ela bate com a original (a IA
    // redesenhou o rosto), tentamos mais uma vez; se falhar de novo, nao
    // entregamos um rosto deformado (services/alinhamento.js).
    const alinhar = async (imagem) => {
      try {
        const a = await alinharGerada({ original: original.png, gerado: imagem, mascara: antes, largura, altura });
        console.log(`[visagismo] alinhamento: escala ${a.escala.toFixed(3)}, desloc ${(a.dx * largura).toFixed(0)}x${(a.dy * altura).toFixed(0)} px, correlacao ${a.correlacao.toFixed(3)} (sem alinhar ${a.semAlinhar.toFixed(3)})`);
        return a;
      } catch (e) {
        console.error('[visagismo] alinhamento falhou, seguindo sem ele:', e.message);
        return { png: imagem, confiavel: true };
      }
    };
    let alinhada = await alinhar(geradoBruto);
    if (!alinhada.confiavel) {
      console.warn('[visagismo] imagem gerada nao corresponde a original; gerando de novo');
      alinhada = await alinhar(await editarCabeloBarba(original.png, prompt));
    }
    if (!alinhada.confiavel) {
      return res.status(502).json({
        error: 'A IA não conseguiu manter o seu rosto nesta simulação. Tente gerar de novo.',
        code: 'SIMULACAO_INCONSISTENTE',
      });
    }
    const gerado = alinhada.png;
    // Contorno do corte novo, para ele nao sair cortado na borda do antigo
    const cabeloDepois = antes && editaCabelo ? await segmentar(gerado, ['hair']) : null;

    let mascara = null;
    try {
      mascara = await montarMascara({ original: original.png, gerado, antes, cabeloAntes, cabeloDepois, largura, altura });
    } catch (e) {
      console.error('[visagismo] falha ao montar a mascara, usando a de antes:', e.message);
      mascara = antes;
    }

    // Fora da mascara, o pixel final vem da foto original.
    const final = mascara
      ? await compor(original.png, gerado, mascara, original.largura, original.altura)
      : await sharp(gerado).jpeg({ quality: 92 }).toBuffer();

    console.log('[visagismo] imagem pronta, bytes:', final.length, '| mascara:', Boolean(mascara));
    return res.json({
      base64: final.toString('base64'),
      contentType: 'image/jpeg',
      editada: true,
      mascara_aplicada: Boolean(mascara),
    });
  } catch (err) {
    if (err.code === 'PREFERENCIA_INVALIDA') return res.status(400).json({ error: err.message, code: err.code });
    console.error('[visagismo] erro imagem-referencia:', err.message);
    return res.status(502).json({ error: err.message ?? 'Erro ao gerar imagem.' });
  }
});

module.exports = router;
