import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { createStackNavigator } from '@react-navigation/stack';
import { Feather } from '@expo/vector-icons';
import BarbeiroHomeScreen from '../screens/barbeiro/BarbeiroHomeScreen';
import AgendaBarbeiroScreen from '../screens/barbeiro/AgendaBarbeiroScreen';
import AgendaScreen from '../screens/barbeiro/AgendaScreen';
import ServicosScreen from '../screens/barbeiro/ServicosScreen';
import BarbeiroPerfilScreen from '../screens/barbeiro/BarbeiroPerfilScreen';
import ChatScreen from '../screens/chat/ChatScreen';
import NotificacoesScreen from '../screens/NotificacoesScreen';
import { usePushToken } from '../hooks/usePushToken';
import { useTheme } from '../contexts/ThemeContext';
import { useEspacoBotoesAndroid } from '../hooks/useEspacoBotoesAndroid';
import { F } from '../lib/theme';

export type BarbeiroTabParamList = {
  BarbeiroHome: undefined;
  // Agenda completa (por dia, proximos, historico). 'Agenda' e a disponibilidade (HORARIOS)
  Agendamentos: undefined;
  Agenda: undefined;
  Servicos: undefined;
  BarbeiroPerfil: undefined;
};

export type BarbeiroStackParamList = {
  BarbeiroTabs: undefined;
  Chat: { outroNome: string; barbeiroId: string; clienteId: string };
  Notificacoes: { papel: 'barbeiro' };
};

const Tab = createBottomTabNavigator<BarbeiroTabParamList>();
const Stack = createStackNavigator<BarbeiroStackParamList>();

const TAB_ICONS: Record<string, any> = {
  BarbeiroHome:   'grid',
  Agendamentos:   'calendar',
  Agenda:         'clock',
  Servicos:       'scissors',
  BarbeiroPerfil: 'user',
};

const TAB_LABELS: Record<string, string> = {
  // Painel do Barbeiro: resumo do dia + financeiro (antes, aba Financeiro separada)
  BarbeiroHome:   'PAINEL',
  Agendamentos:   'AGENDA',
  Agenda:         'HORÁRIOS',
  Servicos:       'SERVIÇOS',
  BarbeiroPerfil: 'PERFIL',
};

function BarbeiroTabs() {
  const { C } = useTheme();
  const espacoBotoes = useEspacoBotoesAndroid();
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        tabBarIcon: ({ focused }) => (
          <Feather name={TAB_ICONS[route.name]} size={18} color={focused ? C.primary : C.mutedFg} />
        ),
        tabBarLabel: TAB_LABELS[route.name] ?? route.name,
        tabBarActiveTintColor: C.primary,
        tabBarInactiveTintColor: C.mutedFg,
        tabBarStyle: {
          backgroundColor: C.card,
          borderTopWidth: 1,
          borderTopColor: C.border,
          height: 60 + espacoBotoes,
          paddingBottom: 8 + espacoBotoes,
          paddingTop: 8,
        },
        tabBarLabelStyle: {
          fontFamily: F.mono,
          fontSize: 8,
          letterSpacing: 1,
        },
        headerShown: false,
      })}
    >
      <Tab.Screen name="BarbeiroHome" component={BarbeiroHomeScreen} />
      <Tab.Screen name="Agendamentos" component={AgendaBarbeiroScreen} />
      <Tab.Screen name="Agenda" component={AgendaScreen} />
      <Tab.Screen name="Servicos" component={ServicosScreen} />
      <Tab.Screen name="BarbeiroPerfil" component={BarbeiroPerfilScreen} />
    </Tab.Navigator>
  );
}

export default function BarbeiroNavigator() {
  const { C } = useTheme();
  usePushToken('barbeiro');
  return (
    <Stack.Navigator screenOptions={{ headerShown: false }}>
      <Stack.Screen name="BarbeiroTabs" component={BarbeiroTabs} />
      <Stack.Screen
        name="Notificacoes"
        component={NotificacoesScreen}
        initialParams={{ papel: 'barbeiro' }}
        options={{
          headerShown: true,
          title: 'NOTIFICAÇÕES',
          headerStyle: { backgroundColor: C.bg },
          headerTintColor: C.primary,
          headerTitleStyle: { fontFamily: F.mono, fontSize: 11, letterSpacing: 2 },
          headerShadowVisible: false,
          headerBackTitle: '',
        }}
      />
      <Stack.Screen
        name="Chat"
        component={ChatScreen}
        options={({ route }) => ({
          headerShown: true,
          title: route.params.outroNome.toUpperCase(),
          headerStyle: { backgroundColor: C.bg },
          headerTintColor: C.primary,
          headerTitleStyle: { fontFamily: F.mono, fontSize: 11, letterSpacing: 2 },
          headerShadowVisible: false,
          headerBackTitle: '',
        })}
      />
    </Stack.Navigator>
  );
}
