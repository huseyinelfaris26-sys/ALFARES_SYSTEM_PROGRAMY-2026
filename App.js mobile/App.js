import React, { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  ActivityIndicator,
  Alert,
  Image,
  KeyboardAvoidingView,
  Platform,
  SafeAreaView,
  ScrollView,
  StatusBar,
  StyleSheet,
  Text,
  TextInput,
  TouchableOpacity,
  View,
} from 'react-native';
import * as ImagePicker from 'expo-image-picker';

// Reads EXPO_PUBLIC_API_URL first (recommended for EAS/Expo), then falls back to this URL
const DEFAULT_API_URL = (process.env.EXPO_PUBLIC_API_URL || 'https://YOUR-APP.onrender.com').replace(/\/+$/, '');
const REQUEST_TIMEOUT_MS = 45000;

const TABS = [
  { key: 'home', label: 'Home' },
  { key: 'weather', label: 'Weather' },
  { key: 'soil', label: 'Soil' },
  { key: 'disease', label: 'Disease' },
  { key: 'modules', label: 'Modules' },
];

const QUICK_CITIES = ['Deir ez-Zor', 'Damascus', 'Aleppo', 'Hama', 'Raqqa'];

async function apiRequest(baseUrl, path, options = {}) {
  const cleanBase = String(baseUrl || '').trim().replace(/\/+$/, '');
  if (!cleanBase || cleanBase.includes('YOUR-APP.onrender.com')) {
    throw new Error('Server URL is not configured yet. Update DEFAULT_API_URL or enter your Render URL in Home.');
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  try {
    const res = await fetch(cleanBase + path, {
      ...options,
      headers: {
        Accept: 'application/json',
        ...(options.headers || {}),
      },
      signal: options.signal || controller.signal,
    });

    const contentType = res.headers.get('content-type') || '';
    const payload = contentType.includes('application/json')
      ? await res.json()
      : await res.text();

    if (!res.ok) {
      const detail =
        typeof payload === 'object' && payload !== null
          ? payload.detail || payload.message || payload.error || JSON.stringify(payload)
          : String(payload || '').slice(0, 200);
      throw new Error('HTTP ' + res.status + (detail ? ' — ' + detail : ''));
    }

    return payload;
  } catch (err) {
    if (err && err.name === 'AbortError') {
      throw new Error('Server timed out (45s). If using Render free tier, wait a moment and retry.');
    }
    throw err;
  } finally {
    clearTimeout(timeoutId);
  }
}

function useApiCall(baseUrl) {
  const [state, setState] = useState({ data: null, error: null, loading: false, latencyMs: null });
  const activeControllerRef = useRef(null);
  const requestIdRef = useRef(0);
  const mountedRef = useRef(true);

  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
      if (activeControllerRef.current) {
        activeControllerRef.current.abort();
      }
    };
  }, []);

  const run = useCallback(
    async (path, options = {}) => {
      if (activeControllerRef.current) {
        activeControllerRef.current.abort();
      }
      const controller = new AbortController();
      activeControllerRef.current = controller;
      const reqId = ++requestIdRef.current;
      const startedAt = Date.now();

      setState({ data: null, error: null, loading: true, latencyMs: null });
      try {
        const data = await apiRequest(baseUrl, path, {
          ...options,
          signal: controller.signal,
        });
        if (mountedRef.current && requestIdRef.current === reqId) {
          setState({
            data,
            error: null,
            loading: false,
            latencyMs: Date.now() - startedAt,
          });
        }
      } catch (err) {
        if (err && err.name === 'AbortError') return;
        if (mountedRef.current && requestIdRef.current === reqId) {
          setState({
            data: null,
            error: String(err?.message || err),
            loading: false,
            latencyMs: null,
          });
        }
      }
    },
    [baseUrl]
  );

  const reset = useCallback(() => {
    setState({ data: null, error: null, loading: false, latencyMs: null });
  }, []);

  return [state, run, reset];
}

function formatKey(key) {
  return String(key)
    .replace(/_/g, ' ')
    .replace(/([a-z])([A-Z])/g, '$1 $2')
    .replace(/^\w/, (c) => c.toUpperCase());
}

function renderValue(val) {
  if (val === null || val === undefined) return '—';
  if (typeof val === 'boolean') return val ? 'Yes' : 'No';
  if (typeof val === 'object') return JSON.stringify(val);
  return String(val);
}

function ResultCard({ data, error, loading, latencyMs }) {
  const [showRaw, setShowRaw] = useState(false);

  if (loading) {
    return (
      <View style={s.loadingBox}>
        <ActivityIndicator size="large" color="#1b5e20" />
        <Text style={s.loadingText}>Contacting server...</Text>
      </View>
    );
  }

  if (error) {
    return (
      <View style={s.errorBox}>
        <Text style={s.errorTitle}>Request Failed</Text>
        <Text style={s.error}>{error}</Text>
      </View>
    );
  }

  if (!data) return null;

  const isPlainObject = typeof data === 'object' && !Array.isArray(data);
  const entries = isPlainObject ? Object.entries(data) : [];

  return (
    <View style={s.card}>
      <View style={s.cardHeader}>
        <Text style={s.cardHeaderTitle}>
          Response {latencyMs != null ? '(' + latencyMs + ' ms)' : ''}
        </Text>
        <TouchableOpacity onPress={() => setShowRaw((v) => !v)}>
          <Text style={s.toggleLink}>{showRaw ? 'Structured View' : 'Raw JSON'}</Text>
        </TouchableOpacity>
      </View>

      {showRaw || !isPlainObject || entries.length === 0 ? (
        <Text style={s.mono} selectable>
          {typeof data === 'string' ? data : JSON.stringify(data, null, 2)}
        </Text>
      ) : (
        <View>
          {entries.map(([k, v]) => (
            <View key={k} style={s.kvRow}>
              <Text style={s.kvKey}>{formatKey(k)}</Text>
              <Text style={s.kvVal} selectable>
                {renderValue(v)}
              </Text>
            </View>
          ))}
        </View>
      )}
    </View>
  );
}

function PrimaryBtn({ text, onPress, disabled, variant = 'primary' }) {
  const isSecondary = variant === 'secondary';
  return (
    <TouchableOpacity
      style={[
        s.btn,
        isSecondary && s.btnSecondary,
        disabled && s.btnDisabled,
      ]}
      onPress={onPress}
      disabled={disabled}
      activeOpacity={0.8}
    >
      <Text style={[s.btnText, isSecondary && s.btnSecondaryText]}>{text}</Text>
    </TouchableOpacity>
  );
}

function HomeScreen({ apiUrl, setApiUrl }) {
  const [draftUrl, setDraftUrl] = useState(apiUrl);
  const [st, run] = useApiCall(apiUrl);
  const needsSetup = !apiUrl || apiUrl.includes('YOUR-APP.onrender.com');

  const applyUrl = () => {
    const cleaned = draftUrl.trim().replace(/\/+$/, '');
    if (!cleaned.startsWith('http://') && !cleaned.startsWith('https://')) {
      Alert.alert('Invalid URL', 'URL must start with https:// or http://');
      return;
    }
    setApiUrl(cleaned);
    Alert.alert('Saved', 'Active server URL updated.');
  };

  return (
    <View>
      <Text style={s.title}>ALFARES SMART AGRICULTURE</Text>
      <Text style={s.sub}>Field diagnostics, weather telemetry, soil analysis &amp; disease detection</Text>

      {needsSetup && (
        <View style={s.warnBox}>
          <Text style={s.warnText}>
            Placeholder URL detected. Enter your live Render backend URL below to test endpoints.
          </Text>
        </View>
      )}

      <View style={s.panel}>
        <Text style={s.label}>Backend Server URL</Text>
        <TextInput
          style={s.input}
          value={draftUrl}
          onChangeText={setDraftUrl}
          placeholder="https://your-service.onrender.com"
          autoCapitalize="none"
          autoCorrect={false}
          keyboardType="url"
        />
        <PrimaryBtn text="Apply Server URL" variant="secondary" onPress={applyUrl} />
      </View>

      <PrimaryBtn
        text={st.loading ? 'Checking Server...' : 'Check Server Health (/health)'}
        disabled={st.loading}
        onPress={() => run('/health')}
      />
      <ResultCard {...st} />
    </View>
  );
}

function WeatherScreen({ apiUrl }) {
  const [city, setCity] = useState('Deir ez-Zor');
  const [st, run] = useApiCall(apiUrl);

  const fetchWeather = (targetCity) => {
    const cleanCity = (targetCity ?? city).trim();
    if (!cleanCity) {
      Alert.alert('Missing City', 'Please enter a city name before requesting weather.');
      return;
    }
    setCity(cleanCity);
    run('/weather/current?city=' + encodeURIComponent(cleanCity));
  };

  return (
    <View>
      <Text style={s.title}>Agricultural Weather</Text>
      <Text style={s.sub}>Live weather conditions for field planning</Text>

      <TextInput
        style={s.input}
        value={city}
        onChangeText={setCity}
        placeholder="Enter city name"
        returnKeyType="search"
        onSubmitEditing={() => fetchWeather()}
      />

      <ScrollView horizontal showsHorizontalScrollIndicator={false} style={{ marginVertical: 6 }}>
        {QUICK_CITIES.map((c) => (
          <TouchableOpacity
            key={c}
            style={[s.chip, city === c && s.chipActive]}
            onPress={() => fetchWeather(c)}
          >
            <Text style={[s.chipText, city === c && s.chipTextActive]}>{c}</Text>
          </TouchableOpacity>
        ))}
      </ScrollView>

      <PrimaryBtn
        text={st.loading ? 'Loading Weather...' : 'Get Current Weather'}
        disabled={st.loading}
        onPress={() => fetchWeather()}
      />
      <ResultCard {...st} />
    </View>
  );
}

function SoilScreen({ apiUrl }) {
  const [st, run] = useApiCall(apiUrl);
  return (
    <View>
      <Text style={s.title}>Soil Analysis</Text>
      <Text style={s.sub}>Retrieve soil moisture, nutrients, and suitability metrics</Text>
      <PrimaryBtn
        text={st.loading ? 'Running Soil Test...' : 'Run Soil Test'}
        disabled={st.loading}
        onPress={() => run('/soil/test')}
      />
      <ResultCard {...st} />
    </View>
  );
}

function DiseaseScreen({ apiUrl }) {
  const [asset, setAsset] = useState(null);
  const [st, run, reset] = useApiCall(apiUrl);

  const pickImage = async (useCamera) => {
    const perm = useCamera
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();

    if (!perm.granted) {
      Alert.alert(
        'Permission Required',
        useCamera
          ? 'Please enable camera access in device settings to capture leaf photos.'
          : 'Please enable photo library access in device settings to select an image.'
      );
      return;
    }

    const pickerFn = useCamera
      ? ImagePicker.launchCameraAsync
      : ImagePicker.launchImageLibraryAsync;

    const result = await pickerFn({
      mediaTypes: ['images'],
      quality: 0.8,
      allowsEditing: true,
    });

    if (!result.canceled && result.assets && result.assets.length > 0) {
      setAsset(result.assets[0]);
      reset();
    }
  };

  const analyzeLeaf = async () => {
    if (!asset?.uri) return;
    const form = new FormData();
    const fileName = asset.fileName || 'leaf_' + Date.now() + '.jpg';
    const mimeType = asset.mimeType || 'image/jpeg';

    if (Platform.OS === 'web') {
      const blob = await (await fetch(asset.uri)).blob();
      form.append('image', blob, fileName);
    } else {
      form.append('image', {
        uri: asset.uri,
        name: fileName,
        type: mimeType,
      });
    }

    run('/disease/predict', { method: 'POST', body: form });
  };

  return (
    <View>
      <Text style={s.title}>Plant Disease Detection</Text>
      <Text style={s.sub}>Capture or upload a clear photo of the affected leaf</Text>

      <PrimaryBtn text="Take Leaf Photo" disabled={st.loading} onPress={() => pickImage(true)} />
      <PrimaryBtn
        text="Choose from Gallery"
        variant="secondary"
        disabled={st.loading}
        onPress={() => pickImage(false)}
      />

      {asset?.uri && (
        <View style={s.panel}>
          <Image source={{ uri: asset.uri }} style={s.img} resizeMode="cover" />
          <PrimaryBtn
            text={st.loading ? 'Analyzing Leaf...' : 'Analyze Disease'}
            disabled={st.loading}
            onPress={analyzeLeaf}
          />
          <PrimaryBtn
            text="Clear Photo"
            variant="secondary"
            disabled={st.loading}
            onPress={() => {
              setAsset(null);
              reset();
            }}
          />
        </View>
      )}

      <ResultCard {...st} />
    </View>
  );
}

function ModulesScreen({ apiUrl }) {
  const [endpoints, setEndpoints] = useState([]);
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState(null);
  const [paramValues, setParamValues] = useState({});
  const [specError, setSpecError] = useState(null);
  const [specLoading, setSpecLoading] = useState(false);
  const [st, run, reset] = useApiCall(apiUrl);

  const loadOpenApiSpec = async () => {
    setSpecLoading(true);
    setSpecError(null);
    try {
      const spec = await apiRequest(apiUrl, '/openapi.json');
      const discovered = [];
      Object.entries(spec?.paths || {}).forEach(([path, ops]) => {
        if (ops?.get) {
          const params = (ops.get.parameters || []).map((p) => ({
            name: p.name,
            in: p.in,
            required: Boolean(p.required),
            description: p.description || '',
          }));
          discovered.push({
            path,
            summary: ops.get.summary || '',
            params,
          });
        }
      });
      setEndpoints(discovered);
    } catch (err) {
      setSpecError(String(err?.message || err));
    } finally {
      setSpecLoading(false);
    }
  };

  const filteredEndpoints = useMemo(() => {
    const q = search.trim().toLowerCase();
    if (!q) return endpoints;
    return endpoints.filter(
      (e) =>
        e.path.toLowerCase().includes(q) ||
        e.summary.toLowerCase().includes(q)
    );
  }, [endpoints, search]);

  const executeSelected = () => {
    if (!selected) return;
    let resolvedPath = selected.path;
    const queryParts = [];

    for (const p of selected.params) {
      const val = (paramValues[p.name] || '').trim();
      if (p.required && !val) {
        Alert.alert('Missing Field', 'Parameter "' + p.name + '" is required.');
        return;
      }
      if (p.in === 'path') {
        resolvedPath = resolvedPath.replace('{' + p.name + '}', encodeURIComponent(val));
      } else if (p.in === 'query' && val) {
        queryParts.push(encodeURIComponent(p.name) + '=' + encodeURIComponent(val));
      }
    }

    const fullPath = resolvedPath + (queryParts.length ? '?' + queryParts.join('&') : '');
    run(fullPath);
  };

  return (
    <View>
      <Text style={s.title}>API Modules Explorer</Text>
      <Text style={s.sub}>Automatically discovers GET endpoints from /openapi.json</Text>

      <PrimaryBtn
        text={specLoading ? 'Loading OpenAPI Spec...' : 'Load Endpoints from Server'}
        disabled={specLoading}
        onPress={loadOpenApiSpec}
      />

      {specLoading && <ActivityIndicator color="#1b5e20" style={{ marginVertical: 10 }} />}
      {specError && <Text style={s.error}>{specError}</Text>}

      {endpoints.length > 0 && (
        <TextInput
          style={s.input}
          value={search}
          onChangeText={setSearch}
          placeholder="Filter endpoints (e.g. crop, satellite, eppo)..."
        />
      )}

      {filteredEndpoints.map((ep) => {
        const isActive = selected?.path === ep.path;
        return (
          <TouchableOpacity
            key={ep.path}
            style={[s.item, isActive && s.itemActive]}
            onPress={() => {
              setSelected(ep);
              setParamValues({});
              reset();
            }}
          >
            <Text style={s.itemText}>GET {ep.path}</Text>
            {ep.summary ? <Text style={s.itemSub}>{ep.summary}</Text> : null}
          </TouchableOpacity>
        );
      })}

      {selected && (
        <View style={s.panel}>
          <Text style={s.label}>Parameters for {selected.path}</Text>
          {selected.params.length === 0 && (
            <Text style={s.sub}>No parameters required.</Text>
          )}
          {selected.params.map((p) => (
            <TextInput
              key={p.name}
              style={s.input}
              placeholder={p.name + (p.required ? ' (required)' : ' (optional)')}
              value={paramValues[p.name] || ''}
              onChangeText={(text) =>
                setParamValues((prev) => ({ ...prev, [p.name]: text }))
              }
            />
          ))}
          <PrimaryBtn
            text={st.loading ? 'Running...' : 'Run ' + selected.path}
            disabled={st.loading}
            onPress={executeSelected}
          />
          <ResultCard {...st} />
        </View>
      )}
    </View>
  );
}

export default function App() {
  const [tab, setTab] = useState('home');
  const [apiUrl, setApiUrl] = useState(DEFAULT_API_URL);

  return (
    <SafeAreaView style={s.root}>
      <StatusBar barStyle="dark-content" backgroundColor="#f4f8f4" />
      <KeyboardAvoidingView
        style={{ flex: 1 }}
        behavior={Platform.OS === 'ios' ? 'padding' : undefined}
      >
        <ScrollView
          contentContainerStyle={s.scrollContent}
          keyboardShouldPersistTaps="handled"
        >
          {tab === 'home' && <HomeScreen apiUrl={apiUrl} setApiUrl={setApiUrl} />}
          {tab === 'weather' && <WeatherScreen apiUrl={apiUrl} />}
          {tab === 'soil' && <SoilScreen apiUrl={apiUrl} />}
          {tab === 'disease' && <DiseaseScreen apiUrl={apiUrl} />}
          {tab === 'modules' && <ModulesScreen apiUrl={apiUrl} />}
        </ScrollView>
      </KeyboardAvoidingView>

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
  root: {
    flex: 1,
    backgroundColor: '#f4f8f4',
    paddingTop: Platform.OS === 'android' ? StatusBar.currentHeight || 0 : 0,
  },
  scrollContent: { padding: 16, paddingBottom: 32 },
  title: { fontSize: 22, fontWeight: 'bold', color: '#1b5e20', marginBottom: 4 },
  sub: { color: '#556b55', marginBottom: 12, fontSize: 13 },
  label: { fontSize: 13, fontWeight: '600', color: '#1b5e20', marginBottom: 4 },
  panel: {
    backgroundColor: '#ffffff',
    borderRadius: 10,
    padding: 12,
    marginVertical: 8,
    borderWidth: 1,
    borderColor: '#dce6dc',
  },
  input: {
    backgroundColor: '#ffffff',
    borderRadius: 8,
    padding: 12,
    marginVertical: 6,
    borderWidth: 1,
    borderColor: '#cbd5cb',
    color: '#1f2937',
  },
  btn: {
    backgroundColor: '#2e7d32',
    padding: 14,
    borderRadius: 8,
    marginVertical: 6,
    alignItems: 'center',
  },
  btnSecondary: {
    backgroundColor: '#eef5ee',
    borderWidth: 1,
    borderColor: '#2e7d32',
  },
  btnDisabled: { opacity: 0.55 },
  btnText: { color: '#ffffff', fontWeight: 'bold', fontSize: 14 },
  btnSecondaryText: { color: '#1b5e20' },
  chip: {
    backgroundColor: '#ffffff',
    borderWidth: 1,
    borderColor: '#cbd5cb',
    borderRadius: 8,
    paddingHorizontal: 12,
    paddingVertical: 8,
    marginRight: 8,
  },
  chipActive: { backgroundColor: '#1b5e20', borderColor: '#1b5e20' },
  chipText: { color: '#334155', fontSize: 12, fontWeight: '600' },
  chipTextActive: { color: '#ffffff' },
  loadingBox: { alignItems: 'center', marginTop: 18, padding: 12 },
  loadingText: { marginTop: 8, color: '#2e7d32', fontSize: 13 },
  card: {
    backgroundColor: '#ffffff',
    borderRadius: 10,
    padding: 12,
    marginTop: 14,
    borderWidth: 1,
    borderColor: '#dce6dc',
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderBottomWidth: 1,
    borderBottomColor: '#edf2ed',
    paddingBottom: 8,
    marginBottom: 8,
  },
  cardHeaderTitle: { fontSize: 12, fontWeight: '700', color: '#1b5e20' },
  toggleLink: { fontSize: 12, fontWeight: '600', color: '#2e7d32' },
  kvRow: {
    paddingVertical: 6,
    borderBottomWidth: 1,
    borderBottomColor: '#f1f5f1',
  },
  kvKey: { fontSize: 11, fontWeight: '600', color: '#64748b' },
  kvVal: { fontSize: 13, color: '#0f172a', marginTop: 2 },
  mono: {
    fontFamily: Platform.OS === 'ios' ? 'Menlo' : 'monospace',
    fontSize: 12,
    color: '#1e293b',
  },
  warnBox: {
    backgroundColor: '#fffbeb',
    borderWidth: 1,
    borderColor: '#fcd34d',
    borderRadius: 8,
    padding: 10,
    marginBottom: 10,
  },
  warnText: { color: '#92400e', fontSize: 12, lineHeight: 18 },
  errorBox: {
    backgroundColor: '#fef2f2',
    borderWidth: 1,
    borderColor: '#fecaca',
    borderRadius: 8,
    padding: 12,
    marginTop: 14,
  },
  errorTitle: { color: '#991b1b', fontWeight: '700', fontSize: 13, marginBottom: 4 },
  error: { color: '#b91c1c', fontSize: 13 },
  img: { width: '100%', height: 240, borderRadius: 8, marginVertical: 10 },
  item: {
    backgroundColor: '#ffffff',
    padding: 12,
    borderRadius: 8,
    marginVertical: 4,
    borderWidth: 1,
    borderColor: '#dce6dc',
  },
  itemActive: { borderColor: '#2e7d32', backgroundColor: '#e8f5e9' },
  itemText: { color: '#1e293b', fontWeight: '600', fontSize: 13 },
  itemSub: { color: '#64748b', fontSize: 12, marginTop: 2 },
  tabs: { flexDirection: 'row', backgroundColor: '#ffffff', borderTopWidth: 1, borderColor: '#dce6dc' },
  tab: { flex: 1, paddingVertical: 12, alignItems: 'center' },
  tabText: { color: '#64748b', fontSize: 12 },
  tabActive: { color: '#1b5e20', fontWeight: 'bold' },
});
