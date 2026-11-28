// Rotulo do cabecalho das telas principais com o simbolo da logo ao lado
// (ex.: [logo] HISTORICO). Mantem o estilo do rotulo de cada tela.
import React from 'react';
import { StyleProp, StyleSheet, Text, TextStyle, View } from 'react-native';
import { useTheme } from '../contexts/ThemeContext';
import LogoMark from './LogoMark';

type Props = { texto: string; estilo: StyleProp<TextStyle> };

export default function RotuloMarca({ texto, estilo }: Props) {
  const { C } = useTheme();
  // A margem de baixo do rotulo passa para a linha, para a logo ficar centralizada no texto
  const { marginBottom, ...resto } = StyleSheet.flatten(estilo) ?? {};
  return (
    <View style={{ flexDirection: 'row', alignItems: 'center', gap: 8, marginBottom }}>
      <LogoMark size={18} color={C.primary} bg={C.bg} line={C.border} />
      <Text style={resto}>{texto}</Text>
    </View>
  );
}
