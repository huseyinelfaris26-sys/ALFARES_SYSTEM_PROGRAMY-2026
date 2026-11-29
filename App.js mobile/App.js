import React, { useState } from 'react';
import {
  View, Text, TextInput, TouchableOpacity, ScrollView, Image,
  ActivityIndicator, StyleSheet, StatusBar, SafeAreaView,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';

// ===== CHANGE THIS LINE ONLY: your public server URL (no trailing slash) =====
const API_URL = 'https://YOUR-APP.onrender.com';
// ==============================================================================

const TABS = [
  { key: 'home', label: 'Home' },
  { key: 'weather', label: 'Weather' },
  { key: 'soil', label: 'Soil' },
  { key: 'disease', label: 'Disease' },
  { key: 'modules', label: 'Modules' },
];

async function api(path, options) {
  const res = await fetch(API_URL + path, options);
  if (!res.ok) throw new Error('HTTP ' + res.status);
  return res.json();
}

function useCall() {
  const [state, setState] = useState({ data: null, error: null, loading: false });
  const run = async (fn) => {
    setState({ data: null, error: null, loading: true });
    try {
      setState({ data: await fn(), error: null, loading: false });
    } catch (e) {
      setState({ data: null, error: String(e.message || e), loading: false });
    }
  };
  return [state, run];
}

function Result({ data, error, loading }) {
  if (loading) return <ActivityIndicator size="large" color="#2e7d32" style={{ marginTop: 20 }} />;
  if (error) return <Text style={s.error}>{error}</Text>;
  if (!data) return null;
  return (
    <View style={s.card}>
      <Text style={s.mono}>{JSON.stringify(data, null, 2)}</Text>
    </View>
  );
}

function Btn({ text, onPress }) {
  return (
    <TouchableOpacity style={s.btn} onPress={onPress}>
      <Text style={s.btnText}>{text}</Text>
    </TouchableOpacity>
  );
}

function Home() {
  const [st, run] = useCall();
  return (
    <View>
      <Text style={s.title}>ALFARES SMART AGRICULTURE</Text>
      <Text style={s.sub}>Check the server connection</Text>
      <Btn text="Check server" onPress={() => run(() => api('/health'))} />
      <Result {...st} />
    </View>
  );
}

function Weather() {
  const [city, setCity] = useState('Deir ez-Zor');
  const [st, run] = useCall();
  return (
    <View>
      <Text style={s.title}>Weather</Text>
      <TextInput style={s.input} value={city} onChangeText={setCity} placeholder="City" />
      <Btn text="Get weather" onPress={() => run(() => api('/weather/current?city=' + encodeURIComponent(city)))} />
      <Result {...st} />
    </View>
  );
}

function Soil() {
  const [st, run] = useCall();
  return (
    <View>
      <Text style={s.title}>Soil</Text>
      <Btn text="Soil test" onPress={() => run(() => api('/soil/test'))} />
      <Result {...st} />
    </View>
  );
}

function Disease() {
  const [uri, setUri] = useState(null);
  const [st, run] = useCall();

  const pick = async (camera) => {
    const perm = camera
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!perm.granted) return;
    const fn = camera ? ImagePicker.launchCameraAsync : ImagePicker.launchImageLibraryAsync;
    const r = await fn({ mediaTypes: ['images'], quality: 0.7 });
    if (!r.canceled) setUri(r.assets[0].uri);
  };

  const send = () =>
    run(async () => {
      const form = new FormData();
      form.append('image', { uri, name: 'leaf.jpg', type: 'image/jpeg' });
      return api('/disease/predict', { method: 'POST', body: form });
    });

  return (
    <View>
      <Text style={s.title}>Plant Disease</Text>
      <Btn text="Take photo" onPress={() => pick(true)} />
      <Btn text="Choose from gallery" onPress={() => pick(false)} />
      {uri && <Image source={{ uri }} style={s.img} />}
      {uri && <Btn text="Analyze" onPress={send} />}
      <Result {...st} />
    </View>
  );
}

// Reads /openapi.json from the server and lists EVERY GET endpoint
// (crop, satellite, eppo, report, ...) so they work without extra code.
function Modules() {
  const [list, setList] = useState([]);
  const [sel, setSel] = useState(null);
  const [vals, setVals] = useState({});
  const [loadErr, setLoadErr] = useState(null);
  const [loading, setLoading] = useState(false);
  const [st, run] = useCall();

  const loadSpec = async () => {
    setLoading(true);
    setLoadErr(null);
    try {
      const spec = await api('/openapi.json');
      const out = [];
      Object.entries(spec.paths).forEach(([p, ops]) => {
        if (ops.get && !p.includes('{')) {
          const params = (ops.get.parameters || []).filter((x) => x.in === 'query').map((x) => x.name);
          out.push({ path: p, params });
        }
      });
      setList(out);
    } catch (e) {
      setLoadErr(String(e.message || e));
    }
    setLoading(false);
  };

  const call = () => {
    const q = sel.params
      .filter((k) => vals[k])
      .map((k) => encodeURIComponent(k) + '=' + encodeURIComponent(vals[k]))
      .join('&');
    run(() => api(sel.path + (q ? '?' + q : '')));
  };

  return (
    <View>
      <Text style={s.title}>All Modules</Text>
      <Btn text="Load endpoints from server" onPress={loadSpec} />
      {loading && <ActivityIndicator color="#2e7d32" />}
      {loadErr && <Text style={s.error}>{loadErr}</Text>}
      {list.map((e) => (
        <TouchableOpacity key={e.path} style={[s.item, sel?.path === e.path && s.itemActive]} onPress={() => { setSel(e); setVals({}); }}>
          <Text style={s.itemText}>GET {e.path}</Text>
        </TouchableOpacity>
      ))}
      {sel && (
        <View style={{ marginTop: 12 }}>
          {sel.params.map((k) => (
            <TextInput key={k} style={s.input} placeholder={k} value={vals[k] || ''} onChangeText={(t) => setVals({ ...vals, [k]: t })} />
          ))}
          <Btn text={'Run ' + sel.path} onPress={call} />
          <Result {...st} />
        </View>
      )}
    </View>
  );
}

export default function App() {
  const [tab, setTab] = useState('home');
  const Screen = { home: Home, weather: Weather, soil: Soil, disease: Disease, modules: Modules }[tab];
  return (
    <SafeAreaView style={s.root}>
      <StatusBar barStyle="dark-content" />
      <ScrollView contentContainerStyle={{ padding: 16 }}>
        <Screen />
      </ScrollView>
      <View style={s.tabs}>
        {TABS.map((t) => (
          <TouchableOpacity key={t.key} style={s.tab} onPress={() => setTab(t.key)}>
            <Text style={[s.tabText, tab === t.key && s.tabActive]}>{t.label}</Text>
          </TouchableOpacity>
        ))}
      </View>
    </SafeAreaView>
  );
}

const s = StyleSheet.create({
  root: { flex: 1, backgroundColor: '#f4f8f4', paddingTop: 30 },
  title: { fontSize: 22, fontWeight: 'bold', color: '#1b5e20', marginBottom: 6 },
  sub: { color: '#555', marginBottom: 12 },
  input: { backgroundColor: '#fff', borderRadius: 8, padding: 12, marginVertical: 6, borderWidth: 1, borderColor: '#ccc' },
  btn: { backgroundColor: '#2e7d32', padding: 14, borderRadius: 8, marginVertical: 6, alignItems: 'center' },
  btnText: { color: '#fff', fontWeight: 'bold' },
  card: { backgroundColor: '#fff', borderRadius: 8, padding: 12, marginTop: 14 },
  mono: { fontFamily: 'monospace', fontSize: 13, color: '#222' },
  error: { color: '#c62828', marginTop: 14 },
  img: { width: '100%', height: 240, borderRadius: 8, marginVertical: 10 },
  item: { backgroundColor: '#fff', padding: 12, borderRadius: 8, marginVertical: 4, borderWidth: 1, borderColor: '#ddd' },
  itemActive: { borderColor: '#2e7d32', backgroundColor: '#e8f5e9' },
  itemText: { color: '#222' },
  tabs: { flexDirection: 'row', backgroundColor: '#fff', borderTopWidth: 1, borderColor: '#ddd' },
  tab: { flex: 1, padding: 14, alignItems: 'center' },
  tabText: { color: '#777', fontSize: 12 },
  tabActive: { color: '#2e7d32', fontWeight: 'bold' },
});
