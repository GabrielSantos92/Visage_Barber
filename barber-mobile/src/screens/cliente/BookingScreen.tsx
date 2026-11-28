import React, { useState, useEffect, useCallback, useRef } from 'react';
import { View, Text, StyleSheet, TouchableOpacity, FlatList, ScrollView, ActivityIndicator, Alert, Image } from 'react-native';
import { Feather } from '@expo/vector-icons';
import { useFocusEffect, useNavigation, useRoute, RouteProp } from '@react-navigation/native';
import { BottomTabNavigationProp } from '@react-navigation/bottom-tabs';
import { StackNavigationProp } from '@react-navigation/stack';
import { useAuth } from '../../contexts/AuthContext';
import { supabase } from '../../lib/supabase';
import { Tables } from '../../types/supabase';
import { useTheme } from '../../contexts/ThemeContext';
import RotuloMarca from '../../components/RotuloMarca';
import { F, Theme } from '../../lib/theme';
import ErroFetch from '../../components/ErroFetch';
import { ClienteStackParamList, ClienteTabParamList } from '../../navigation/ClienteNavigator';
import { buscarHorariosDisponiveis, RestricaoDiaria, verificarRegraDiaria } from '../../lib/disponibilidade';
import { interpretarErroAgendamento } from '../../lib/horarios';
import { servicoAgendavel } from '../../lib/etapas';
import { buscarNotasBarbeiros, formatarNota, NotaBarbeiro } from '../../lib/notasBarbeiros';
import AvisoDadosSalvos from '../../components/AvisoDadosSalvos';
import { FalhaAtualizacao, useCacheDaTela } from '../../hooks/useCacheDaTela';
import { VALIDADE, gravarCache, invalidarCache, lerCache } from '../../lib/cacheLocal';
import { MENSAGEM_SEM_CONEXAO, ehFalhaDeConexao, mensagemDeErro } from '../../lib/conexao';

type Barbeiro = Tables<'barbeiros'>;
type Servico  = Tables<'servicos'>;

const STEPS = ['BARBEIRO', 'SERVIÇO', 'DATA', 'HORÁRIO', 'CONFIRMAR'];

export default function BookingScreen() {
  const { C } = useTheme();
  const s = React.useMemo(() => makeStyles(C), [C]);

  const route = useRoute<RouteProp<ClienteTabParamList, 'Agendar'>>();
  const navigation = useNavigation<BottomTabNavigationProp<ClienteTabParamList>>();
  const { user } = useAuth();
  const [step, setStep]                     = useState(0);
  const [barbeiros, setBarbeiros]           = useState<Barbeiro[]>([]);
  const [notas, setNotas]                   = useState<Record<string, NotaBarbeiro>>({});
  const [servicos, setServicos]             = useState<Servico[]>([]);
  const [horarios, setHorarios]             = useState<string[]>([]);
  const [selectedBarbeiro, setSelectedBarbeiro] = useState<Barbeiro | null>(null);
  const [selectedServico, setSelectedServico]   = useState<Servico | null>(null);
  const [selectedData, setSelectedData]         = useState<Date | null>(null);
  const [selectedHorario, setSelectedHorario]   = useState<string | null>(null);
  const [loading, setLoading]               = useState(false);
  const [loadingBarbeiros, setLoadingBarbeiros] = useState(true);
  const [submitting, setSubmitting]         = useState(false);
  const [erroBarbeiros, setErroBarbeiros]   = useState<string | null>(null);
  // Limite de 3 por dia ou servico repetido no dia: a data escolhida nao avanca
  const [restricao, setRestricao]           = useState<RestricaoDiaria | null>(null);
  const [verificandoData, setVerificandoData] = useState(false);
  const verificacaoRef = useRef(0);
  const scrollRef = useRef<ScrollView>(null);
  // Servicos do barbeiro escolhido e horarios livres: com estado de carga e de
  // erro proprios (antes, sem internet, apareciam como "nenhum disponivel")
  const [carregandoServicos, setCarregandoServicos] = useState(false);
  const [erroServicos, setErroServicos]     = useState<string | null>(null);
  const [avisoServicos, setAvisoServicos]   = useState<{ salvoEm: number | null; falha: FalhaAtualizacao }>({ salvoEm: null, falha: null });
  const pedidoServicos = useRef(0);
  const [erroHorarios, setErroHorarios]     = useState<string | null>(null);

  // Barbeiros salvos da ultima carga (catalogo, desta conta): a lista aparece na
  // hora e o banco atualiza em seguida. Horarios livres nunca vem do aparelho.
  const cacheBarbeiros = useCacheDaTela<Barbeiro[]>(user ? 'agendar:barbeiros' : null, VALIDADE.catalogo);
  useEffect(() => {
    cacheBarbeiros.restaurar((lista) => { setBarbeiros(lista); setLoadingBarbeiros(false); });
  }, [cacheBarbeiros.restaurar]);

  useEffect(() => { fetchBarbeiros(); }, []);

  // A aba continua montada ao trocar de tela: recarrega as notas a cada foco
  // para refletir avaliacoes feitas depois da primeira carga
  // Ao sair da aba pela navegacao inferior, o agendamento em andamento recomeca
  // da primeira etapa, como no site (la a pagina e desmontada ao trocar de rota)
  useFocusEffect(useCallback(() => {
    buscarNotasBarbeiros().then(setNotas);
    return () => reset();
  }, []));

  useEffect(() => {
    const id = route.params?.initialBarbeiroId;
    if (!id || barbeiros.length === 0) return;
    const match = barbeiros.find((b) => b.id === id);
    if (match) {
      setSelectedBarbeiro(match);
      setStep(1);
      navigation.setParams({ initialBarbeiroId: undefined });
    }
  }, [route.params?.initialBarbeiroId, barbeiros]);

  // O carregamento inicial ja comeca ligado; com barbeiros salvos na tela, a
  // atualizacao acontece sem esconder a lista
  async function fetchBarbeiros() {
    try {
      const { data, error } = await supabase.from('barbeiros').select('*').eq('ativo', true);
      if (error) throw error;
      setBarbeiros(data ?? []);
      setErroBarbeiros(null);
      cacheBarbeiros.salvar(data ?? []);
    } catch (e: any) {
      if (!cacheBarbeiros.falhou(e)) setErroBarbeiros(mensagemDeErro(e, 'Erro ao carregar barbeiros.'));
    }
    setLoadingBarbeiros(false);
  }

  useEffect(() => {
    if (!selectedBarbeiro) return;
    setSelectedServico(null); setSelectedData(null); setSelectedHorario(null);
    carregarServicos(selectedBarbeiro.id);
  }, [selectedBarbeiro]);

  // Servicos do barbeiro: os salvos aparecem na hora; o banco atualiza em seguida
  async function carregarServicos(barbeiroId: string) {
    const pedido = ++pedidoServicos.current;
    const chave = `agendar:servicos:${barbeiroId}`;
    setErroServicos(null);
    setAvisoServicos({ salvoEm: null, falha: null });
    setServicos([]);
    setCarregandoServicos(true);
    const salvo = user ? await lerCache<Servico[]>(user.id, chave, VALIDADE.catalogo) : null;
    if (pedido !== pedidoServicos.current) return;
    if (salvo) {
      setServicos(salvo.dados);
      setCarregandoServicos(false);
    }
    const { data, error } = await supabase.from('barbeiro_servicos').select('servico_id, servicos(*)').eq('barbeiro_id', barbeiroId);
    if (pedido !== pedidoServicos.current) return;
    setCarregandoServicos(false);
    if (error) {
      if (salvo) setAvisoServicos({ salvoEm: salvo.salvoEm, falha: ehFalhaDeConexao(error) ? 'conexao' : 'outra' });
      else setErroServicos(mensagemDeErro(error, 'Não foi possível carregar os serviços.'));
      return;
    }
    // Servico com pausa ainda sem os tempos configurados nao e oferecido
    const lista = (data ?? []).map((bs: any) => bs.servicos).filter((sv: Servico | null) => sv && servicoAgendavel(sv));
    setServicos(lista);
    if (user) gravarCache(user.id, chave, lista);
  }

  useEffect(() => {
    if (!selectedBarbeiro || !selectedServico || !selectedData) return;
    fetchHorarios(selectedBarbeiro.id, selectedServico, selectedData);
  }, [selectedBarbeiro, selectedServico, selectedData]);

  // Calculado pelo banco: considera so os periodos em que o barbeiro precisa estar
  // presente (pausas de coloracao ficam livres) e os outros agendamentos do cliente
  async function fetchHorarios(barbeiroId: string, servico: Servico, data: Date) {
    setLoading(true);
    setErroHorarios(null);
    try {
      setHorarios(await buscarHorariosDisponiveis(barbeiroId, servico, data));
    } catch (e) {
      setHorarios([]);
      // Sem resposta do banco nao da para saber os horarios livres: diz isso,
      // em vez de "sem horarios disponiveis"
      setErroHorarios(mensagemDeErro(e, 'Não foi possível consultar os horários deste dia.'));
    }
    setLoading(false);
  }

  // O banco diz se o cliente ainda pode agendar esse servico nesse dia antes de
  // mostrar os horarios. Sem resposta, deixa seguir: o banco valida ao confirmar.
  async function escolherData(d: Date) {
    setSelectedData(d); setSelectedHorario(null); setRestricao(null);
    if (!selectedServico) return;
    const pedido = ++verificacaoRef.current;
    setVerificandoData(true);
    let r: RestricaoDiaria | null = null;
    try { r = await verificarRegraDiaria(selectedServico.id, d); } catch {}
    if (pedido !== verificacaoRef.current) return;
    setVerificandoData(false);
    if (r) { setRestricao(r); return; }
    setStep(3);
  }

  async function confirmar() {
    if (!user || !selectedBarbeiro || !selectedServico || !selectedData || !selectedHorario) return;
    setSubmitting(true);
    const [h, m] = selectedHorario.split(':').map(Number);
    const dataHora = new Date(selectedData); dataHora.setHours(h, m, 0, 0);
    const { data: novo, error } = await supabase.from('agendamentos').insert({
      cliente_id: user.id, barbeiro_id: selectedBarbeiro.id,
      servico_id: selectedServico.id, data_hora: dataHora.toISOString(),
      status: 'confirmado',
    }).select('id').single();
    setSubmitting(false);
    // Sem conexao o agendamento nao e dado como feito. Se a conexao caiu durante
    // o envio, o banco pode ter registrado: o cliente confere antes de repetir.
    if (error && ehFalhaDeConexao(error)) {
      Alert.alert('Sem conexão', `${MENSAGEM_SEM_CONEXAO} Se a conexão caiu durante o envio, confira em Meus Agendamentos antes de tentar de novo.`);
      return;
    }
    // O banco recusa horarios sobrepostos (do barbeiro ou do proprio cliente)
    if (error) {
      const { mensagem, horarioIndisponivel } = interpretarErroAgendamento(error);
      if (error.details === 'LIMITE_DIARIO' || error.details === 'SERVICO_REPETIDO') {
        // Ex.: outro agendamento feito em outro aparelho: volta para a data
        Alert.alert('Não foi possível agendar', mensagem);
        setSelectedHorario(null);
        setRestricao({ motivo: error.details, mensagem });
        setStep(2);
      } else if (horarioIndisponivel) {
        Alert.alert('Horário indisponível', mensagem);
        setSelectedHorario(null); setStep(3);
        fetchHorarios(selectedBarbeiro.id, selectedServico, selectedData);
      } else {
        Alert.alert('Erro', mensagem);
      }
      return;
    }

    // O aviso ao barbeiro sai pelo banco (gatilho notificar_novo_agendamento)

    // Inicio e Meus Agendamentos salvos ficaram antigos: buscam de novo no banco
    invalidarCache(user.id, ['cliente:inicio', 'cliente:agendamentos']);

    // Agendado: segue para escolher como pagar (PIX, cartao ou na barbearia)
    Alert.alert('Agendado!', 'Seu horário foi reservado. Agora escolha como pagar.', [{
      text: 'ESCOLHER PAGAMENTO',
      onPress: () => {
        reset();
        if (novo) navigation.getParent<StackNavigationProp<ClienteStackParamList>>()?.navigate('Pagamento', { agendamentoId: novo.id });
      },
    }]);
  }

  function reset() {
    setStep(0); setSelectedBarbeiro(null); setSelectedServico(null);
    setSelectedData(null); setSelectedHorario(null); setHorarios([]); setErroHorarios(null);
    setRestricao(null); setVerificandoData(false);
    // Descarta a checagem de data ainda em andamento: ela nao pode avancar a etapa depois
    verificacaoRef.current++;
    scrollRef.current?.scrollTo({ y: 0, animated: false });
  }

  const dias = Array.from({ length: 14 }, (_, i) => {
    const d = new Date(); d.setDate(d.getDate() + i + 1); return d;
  }).filter(d => d.getDay() !== 0);

  const DIAS_SEMANA = ['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'];
  const MESES = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];

  return (
    <View style={s.screen}>
      <View style={s.pageHeader}>
        <RotuloMarca texto="NOVO AGENDAMENTO" estilo={s.pageLabel} />
        <Text style={s.pageTitle}>Agendar Horário</Text>
      </View>

      <View style={s.stepsRow}>
        {STEPS.map((label, i) => (
          <React.Fragment key={label}>
            <TouchableOpacity onPress={() => i < step && setStep(i)} disabled={i >= step}>
              <View style={[s.stepDot, i === step && s.stepDotActive, i < step && s.stepDotDone]}>
                {i < step
                  ? <Feather name="check" size={10} color={C.primaryFg} />
                  : <Text style={[s.stepNum, i === step && s.stepNumActive]}>{i + 1}</Text>}
              </View>
            </TouchableOpacity>
            {i < STEPS.length - 1 && <View style={[s.stepLine, i < step && s.stepLineDone]} />}
          </React.Fragment>
        ))}
      </View>
      <Text style={s.stepLabel}>{STEPS[step]}</Text>

      <ScrollView ref={scrollRef} contentContainerStyle={{ padding: 24, paddingBottom: 40 }}>

        {step === 0 && (
          <>
            {erroBarbeiros && <ErroFetch message={erroBarbeiros} onRetry={() => { setErroBarbeiros(null); setLoadingBarbeiros(true); fetchBarbeiros(); }} />}
            <AvisoDadosSalvos salvoEm={cacheBarbeiros.salvoEm} falha={cacheBarbeiros.falha} onTentar={fetchBarbeiros} />
            {loadingBarbeiros && <ActivityIndicator color={C.accent} style={{ marginTop: 24 }} />}
            {!loadingBarbeiros && !erroBarbeiros && barbeiros.length === 0 && (
              <View style={{ alignItems: 'center', marginTop: 40 }}>
                <Text style={{ fontFamily: F.mono, fontSize: 10, color: C.mutedFg, letterSpacing: 1.5, marginBottom: 8 }}>SEM BARBEIROS</Text>
                <Text style={{ fontFamily: F.sans, fontSize: 13, color: C.mutedFg, textAlign: 'center' }}>
                  Nenhum barbeiro disponível no momento.{'\n'}Tente novamente mais tarde.
                </Text>
              </View>
            )}
            {!loadingBarbeiros && barbeiros.map((b, i) => (
              <TouchableOpacity key={b.id} style={[s.option, i < barbeiros.length - 1 && s.optionBorder]}
                onPress={() => { setSelectedBarbeiro(b); setStep(1); }}>
                <View style={s.optionLeft}>
                  <View style={s.avatar}>
                    {(b as any).foto_url
                      ? <Image source={{ uri: (b as any).foto_url }} style={{ width: 40, height: 40 }} />
                      : <Text style={s.avatarText}>{b.nome[0]}</Text>
                    }
                  </View>
                  <View>
                    <Text style={s.optionName}>{b.nome}</Text>
                    <Text style={s.optionSub}>{b.especialidade ?? 'Especialista'}</Text>
                    {notas[b.id] && (
                      <View style={s.rating}>
                        <Feather name="star" size={11} color={C.accent} />
                        <Text style={s.ratingNota}>{formatarNota(notas[b.id].media)}</Text>
                        <Text style={s.ratingTotal}>
                          ({notas[b.id].total} {notas[b.id].total === 1 ? 'avaliação' : 'avaliações'})
                        </Text>
                      </View>
                    )}
                  </View>
                </View>
                <Feather name="chevron-right" size={16} color={C.mutedFg} />
              </TouchableOpacity>
            ))}
          </>
        )}

        {step === 1 && (
          <>
            {carregandoServicos && <ActivityIndicator color={C.accent} style={{ marginTop: 8 }} />}
            {!!erroServicos && selectedBarbeiro && (
              <ErroFetch message={erroServicos} onRetry={() => carregarServicos(selectedBarbeiro.id)} />
            )}
            {selectedBarbeiro && (
              <AvisoDadosSalvos salvoEm={avisoServicos.salvoEm} falha={avisoServicos.falha} onTentar={() => carregarServicos(selectedBarbeiro.id)} />
            )}
            {!carregandoServicos && !erroServicos && servicos.length === 0 && <Text style={s.empty}>Nenhum serviço disponível.</Text>}
            {servicos.map((sv, i) => (
              <TouchableOpacity key={sv.id} style={[s.option, i < servicos.length - 1 && s.optionBorder]}
                onPress={() => { setSelectedServico(sv); setRestricao(null); setStep(2); }}>
                <View>
                  <Text style={s.optionName}>{sv.nome}</Text>
                  <Text style={s.optionSub}>{sv.duracao_min} min</Text>
                </View>
                <View style={{ alignItems: 'flex-end' }}>
                  <Text style={s.preco}>R$ {sv.preco.toFixed(2)}</Text>
                  <Feather name="chevron-right" size={14} color={C.mutedFg} />
                </View>
              </TouchableOpacity>
            ))}
            <BackBtn onPress={() => setStep(0)} C={C} />
          </>
        )}

        {step === 2 && (
          <>
            <View style={s.diasGrid}>
              {dias.map((d) => {
                const ativo = selectedData?.toDateString() === d.toDateString();
                return (
                  <TouchableOpacity key={d.toISOString()} style={[s.diaBtn, ativo && s.diaBtnAtivo]}
                    onPress={() => escolherData(d)} disabled={verificandoData}>
                    <Text style={[s.diaSemana, ativo && { color: C.primaryFg }]}>{DIAS_SEMANA[d.getDay()]}</Text>
                    <Text style={[s.diaDia, ativo && { color: C.primaryFg }]}>{d.getDate()}</Text>
                    <Text style={[s.diaMes, ativo && { color: C.primaryFg }]}>{MESES[d.getMonth()]}</Text>
                  </TouchableOpacity>
                );
              })}
            </View>
            {verificandoData && <ActivityIndicator color={C.primary} style={{ marginTop: 16 }} />}
            {!!restricao && !verificandoData && (
              <View style={s.restricao} accessibilityRole="alert">
                <Feather name="alert-circle" size={14} color={C.destructive} />
                <Text style={s.restricaoTexto}>{restricao.mensagem}</Text>
              </View>
            )}
            <BackBtn onPress={() => setStep(1)} C={C} />
          </>
        )}

        {step === 3 && (
          <>
            {loading ? <ActivityIndicator color={C.accent} /> : (
              <>
                {!!erroHorarios && selectedBarbeiro && selectedServico && selectedData && (
                  <ErroFetch message={erroHorarios} onRetry={() => fetchHorarios(selectedBarbeiro.id, selectedServico, selectedData)} />
                )}
                {!erroHorarios && horarios.length === 0 && <Text style={s.empty}>Sem horários disponíveis neste dia.</Text>}
                <View style={s.horariosGrid}>
                  {horarios.map((h) => {
                    const ativo = selectedHorario === h;
                    return (
                      <TouchableOpacity key={h} style={[s.horarioBtn, ativo && s.horarioBtnAtivo]}
                        onPress={() => { setSelectedHorario(h); setStep(4); }}>
                        <Text style={[s.horarioText, ativo && { color: C.primaryFg }]}>{h}</Text>
                      </TouchableOpacity>
                    );
                  })}
                </View>
              </>
            )}
            <BackBtn onPress={() => setStep(2)} C={C} />
          </>
        )}

        {step === 4 && selectedBarbeiro && selectedServico && selectedData && selectedHorario && (
          <>
            <View style={s.resumo}>
              <ResumoRow label="BARBEIRO" value={selectedBarbeiro.nome} C={C} />
              <ResumoRow label="SERVIÇO"  value={selectedServico.nome} C={C} />
              <ResumoRow label="DATA"     value={selectedData.toLocaleDateString('pt-BR', { weekday: 'long', day: 'numeric', month: 'long' })} C={C} />
              <ResumoRow label="HORÁRIO"  value={selectedHorario} C={C} />
              <ResumoRow label="DURAÇÃO"  value={`${selectedServico.duracao_min} min`} C={C} />
              <ResumoRow label="VALOR"    value={`R$ ${selectedServico.preco.toFixed(2)}`} accent C={C} />
            </View>

            <TouchableOpacity style={s.btnPrimary} onPress={confirmar} disabled={submitting}>
              {submitting
                ? <ActivityIndicator color={C.primaryFg} size="small" />
                : <Text style={s.btnPrimaryText}>CONFIRMAR AGENDAMENTO</Text>}
            </TouchableOpacity>

            <BackBtn onPress={() => setStep(3)} C={C} />
          </>
        )}

      </ScrollView>
    </View>
  );
}

function BackBtn({ onPress, C }: { onPress: () => void; C: Theme }) {
  return (
    <TouchableOpacity onPress={onPress} style={{ flexDirection: 'row', alignItems: 'center', marginTop: 20 }}>
      <Feather name="arrow-left" size={13} color={C.mutedFg} />
      <Text style={{ fontFamily: F.mono, fontSize: 10, color: C.mutedFg, marginLeft: 6, letterSpacing: 1.5 }}>VOLTAR</Text>
    </TouchableOpacity>
  );
}

function ResumoRow({ label, value, accent, C }: { label: string; value: string; accent?: boolean; C: Theme }) {
  return (
    <View style={{ flexDirection: 'row', justifyContent: 'space-between', paddingVertical: 12, borderBottomWidth: 1, borderBottomColor: C.border }}>
      <Text style={{ fontFamily: F.mono, fontSize: 10, color: C.mutedFg, letterSpacing: 1.5 }}>{label}</Text>
      <Text style={{ fontFamily: F.sansMedium, fontSize: 14, color: accent ? C.accent : C.primary, flex: 1, textAlign: 'right' }}>{value}</Text>
    </View>
  );
}

function makeStyles(C: Theme) {
  return StyleSheet.create({
    screen:         { flex: 1, backgroundColor: C.bg },
    pageHeader:     { paddingHorizontal: 24, paddingTop: 56, paddingBottom: 16, borderBottomWidth: 1, borderBottomColor: C.border },
    pageLabel:      { fontFamily: F.mono, fontSize: 10, color: C.mutedFg, letterSpacing: 1.5, marginBottom: 4 },
    pageTitle:      { fontFamily: F.sansLight, fontSize: 26, color: C.primary, letterSpacing: -0.5 },
    stepsRow:       { flexDirection: 'row', alignItems: 'center', paddingHorizontal: 24, paddingVertical: 16 },
    stepDot:        { width: 24, height: 24, borderWidth: 1, borderColor: C.border, justifyContent: 'center', alignItems: 'center' },
    stepDotActive:  { borderColor: C.primary, backgroundColor: C.primary },
    stepDotDone:    { borderColor: C.muted, backgroundColor: C.muted },
    stepNum:        { fontFamily: F.mono, fontSize: 10, color: C.mutedFg },
    stepNumActive:  { color: C.primaryFg },
    stepLine:       { flex: 1, height: 1, backgroundColor: C.border, marginHorizontal: 4 },
    stepLineDone:   { backgroundColor: C.muted },
    stepLabel:      { fontFamily: F.mono, fontSize: 10, color: C.accent, letterSpacing: 1.5, paddingHorizontal: 24, marginBottom: 4 },
    option:         { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingVertical: 16 },
    optionBorder:   { borderBottomWidth: 1, borderBottomColor: C.border },
    optionLeft:     { flexDirection: 'row', alignItems: 'center' },
    avatar:         { width: 40, height: 40, borderWidth: 1, borderColor: C.border, justifyContent: 'center', alignItems: 'center', marginRight: 14 },
    avatarText:     { fontFamily: F.mono, fontSize: 15, color: C.primary },
    optionName:     { fontFamily: F.sansMedium, fontSize: 15, color: C.primary, marginBottom: 2 },
    optionSub:      { fontFamily: F.sans, fontSize: 12, color: C.mutedFg },
    rating:         { flexDirection: 'row', alignItems: 'center', gap: 4, marginTop: 3 },
    ratingNota:     { fontFamily: F.sansMedium, fontSize: 12, color: C.primary },
    ratingTotal:    { fontFamily: F.sans, fontSize: 11, color: C.mutedFg },
    preco:          { fontFamily: F.sansMedium, fontSize: 15, color: C.primary, marginBottom: 2 },
    diasGrid:       { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
    restricao:      { flexDirection: 'row', alignItems: 'flex-start', gap: 8, borderWidth: 1, borderColor: C.destructive, padding: 12, marginTop: 16 },
    restricaoTexto: { flex: 1, fontFamily: F.sans, fontSize: 13, color: C.destructive, lineHeight: 19 },
    diaBtn:         { borderWidth: 1, borderColor: C.border, padding: 10, alignItems: 'center', width: '22%' },
    diaBtnAtivo:    { backgroundColor: C.primary, borderColor: C.primary },
    diaSemana:      { fontFamily: F.mono, fontSize: 9, color: C.mutedFg, letterSpacing: 1 },
    diaDia:         { fontFamily: F.sansMedium, fontSize: 18, color: C.primary, marginVertical: 2 },
    diaMes:         { fontFamily: F.mono, fontSize: 9, color: C.mutedFg },
    horariosGrid:   { flexDirection: 'row', flexWrap: 'wrap', gap: 8 },
    horarioBtn:     { borderWidth: 1, borderColor: C.border, paddingVertical: 10, paddingHorizontal: 14 },
    horarioBtnAtivo:{ backgroundColor: C.primary, borderColor: C.primary },
    horarioText:    { fontFamily: F.mono, fontSize: 13, color: C.primary },
    resumo:         { borderWidth: 1, borderColor: C.border, marginBottom: 24 },
    btnPrimary:     { backgroundColor: C.primary, paddingVertical: 16, alignItems: 'center' },
    btnPrimaryText: { fontFamily: F.mono, fontSize: 11, color: C.primaryFg, letterSpacing: 2.5 },
    empty:          { fontFamily: F.sans, color: C.mutedFg, textAlign: 'center', marginTop: 20 },
  });
}
