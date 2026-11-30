// Espaco extra embaixo da barra de abas quando o Android usa os tres botoes
// (recentes, inicio, voltar). Essa barra do sistema ocupa cerca de 48 dp e
// cobria as abas; com ela, as abas sobem o tanto que ela ocupa. Na navegacao
// por gestos (so a linha embaixo, de 0 a uns 24 dp) devolve 0 e nada muda.
import { useContext } from 'react';
import { Platform } from 'react-native';
import { SafeAreaInsetsContext, initialWindowMetrics } from 'react-native-safe-area-context';

const LIMITE_GESTOS = 32;

export function useEspacoBotoesAndroid(): number {
  const insets = useContext(SafeAreaInsetsContext) ?? initialWindowMetrics?.insets;
  const baixo = insets?.bottom ?? 0;
  return Platform.OS === 'android' && baixo > LIMITE_GESTOS ? baixo : 0;
}
