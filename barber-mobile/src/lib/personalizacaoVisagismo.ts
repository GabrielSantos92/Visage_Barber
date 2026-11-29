// Opcoes do visagismo personalizado. As chaves sao as mesmas do backend
// (backend/src/services/personalizacao.js), que transforma cada uma em um texto
// fixo para as IAs; o mesmo arquivo existe no site (cut-advisor-pro/src/lib/
// personalizacaoVisagismo.ts). Um teste confere as tres listas.

export type CampoPreferencia = 'estilo' | 'barba' | 'cor_cabelo';
export type Preferencias = Partial<Record<CampoPreferencia, string>>;

// valor '' = padrao (a IA decide / cor natural): nao e enviado ao backend
// oculta: a opcao continua valendo no backend e no resumo das analises salvas,
// mas nao aparece para escolher (estilos de barba escondidos ate o TCC em
// 05/12/2026: a mascara nem sempre pega o bigode e a IA nao o raspa)
type Opcao = { valor: string; rotulo: string; resumo?: string; oculta?: boolean };

// dica: frase curta mostrada abaixo das opcoes do grupo
export const GRUPOS_PERSONALIZACAO: { campo: CampoPreferencia; titulo: string; dica?: string; opcoes: Opcao[] }[] = [
  {
    campo: 'estilo',
    titulo: 'Estilo do corte',
    opcoes: [
      { valor: '', rotulo: 'A IA decide' },
      { valor: 'formal', rotulo: 'Formal', resumo: 'Estilo formal' },
      { valor: 'moderno', rotulo: 'Moderno', resumo: 'Estilo moderno' },
      { valor: 'descolado', rotulo: 'Descolado', resumo: 'Estilo descolado' },
      { valor: 'discreto', rotulo: 'Discreto', resumo: 'Estilo discreto' },
      { valor: 'manter', rotulo: 'Manter meu corte', resumo: 'Corte atual mantido' },
    ],
  },
  {
    campo: 'barba',
    titulo: 'Barba',
    // Volta junto com as opcoes ocultas: dica: "Só barba, só bigode, barba e bigode e só cavanhaque
    // são feitos a partir dos pelos que você já tem: a simulação apara e modela, mas não cria barba
    // onde ela não cresce."
    opcoes: [
      { valor: '', rotulo: 'A IA decide' },
      { valor: 'sem', rotulo: 'Sem barba', resumo: 'Sem barba', oculta: true },
      { valor: 'manter', rotulo: 'Manter a atual', resumo: 'Barba atual mantida' },
      { valor: 'so_barba', rotulo: 'Só barba', resumo: 'Só barba, sem bigode', oculta: true },
      { valor: 'so_bigode', rotulo: 'Só bigode', resumo: 'Só bigode', oculta: true },
      { valor: 'barba_bigode', rotulo: 'Barba e bigode', resumo: 'Barba e bigode', oculta: true },
      { valor: 'cavanhaque', rotulo: 'Só cavanhaque', resumo: 'Só cavanhaque, sem bigode', oculta: true },
    ],
  },
  {
    campo: 'cor_cabelo',
    titulo: 'Cor do cabelo',
    opcoes: [
      { valor: '', rotulo: 'Natural' },
      { valor: 'loiro', rotulo: 'Loiro', resumo: 'Cabelo loiro' },
      { valor: 'platinado', rotulo: 'Platinado', resumo: 'Cabelo platinado' },
      { valor: 'castanho', rotulo: 'Castanho', resumo: 'Cabelo castanho' },
      { valor: 'preto', rotulo: 'Preto', resumo: 'Cabelo preto' },
      { valor: 'ruivo', rotulo: 'Ruivo', resumo: 'Cabelo ruivo' },
      { valor: 'luzes', rotulo: 'Luzes', resumo: 'Cabelo com luzes' },
    ],
  },
];

// So as escolhas feitas; undefined quando ficou tudo no padrao (a analise
// segue exatamente como era antes da personalizacao)
export function preferenciasParaEnvio(p: Preferencias): Preferencias | undefined {
  const escolhas = Object.fromEntries(Object.entries(p).filter(([, v]) => v)) as Preferencias;
  return Object.keys(escolhas).length ? escolhas : undefined;
}

// Mesma regra do backend: manter corte e barba sem mudar a cor nao deixa nada para simular
export function semMudanca(p: Preferencias): boolean {
  return p.estilo === 'manter' && p.barba === 'manter' && !p.cor_cabelo;
}

// Pedido em texto curto, para a tela de resultado (ex.: ['Estilo formal', 'Sem barba'])
export function resumoPreferencias(p?: Preferencias | null): string[] {
  if (!p) return [];
  return GRUPOS_PERSONALIZACAO.flatMap(({ campo, opcoes }) => {
    const opcao = opcoes.find((o) => o.valor && o.valor === p[campo]);
    return opcao?.resumo ? [opcao.resumo] : [];
  });
}

// Opcoes que aparecem para escolher
export const opcoesVisiveis = (opcoes: Opcao[]) => opcoes.filter((o) => !o.oculta);
