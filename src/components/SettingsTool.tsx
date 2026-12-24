import { useEffect, useState } from 'react';
import { api, apiBase } from '../api';

const FIELDS = [
  ['llm_api_key', 'Ключ LLM / эмбеддингов'],
  ['llm_base_url', 'База LLM API'],
  ['llm_model', 'Модель чата'],
  ['embed_model', 'Модель эмбеддингов'],
  ['whisper_api_key', 'Ключ Whisper (если другой)'],
  ['telegram_api_id', 'Telegram api_id'],
  ['telegram_api_hash', 'Telegram api_hash'],
];

export default function SettingsTool() {
  const [values, setValues] = useState<Record<string, string>>({
    llm_base_url: 'https://openrouter.ai/api/v1',
    llm_model: 'openai/gpt-4o-mini',
    embed_model: 'openai/text-embedding-3-small',
  });
  const [apiUrl, setApiUrl] = useState(localStorage.getItem('sage-api-url') || '');
  const [phone, setPhone] = useState('');
  const [code, setCode] = useState('');
  const [password, setPassword] = useState('');
  const [status, setStatus] = useState('');

  useEffect(() => {
    api<Record<string, string>>('/api/settings')
      .then((data) => setValues((prev) => ({ ...prev, ...data })))
      .catch(() => setStatus('Бэкенд не запущен.'));
  }, []);

  const save = async () => {
    localStorage.setItem('sage-api-url', apiUrl);
    await api('/api/settings', { method: 'POST', body: JSON.stringify({ values }) });
    setStatus('Настройки сохранены. Обновите страницу, если меняли адрес API.');
  };

  return (
    <div className="space-y-4 rounded-xl border bg-white p-6">
      <h2 className="text-2xl font-bold">Настройки</h2>
      <label className="block text-sm">Адрес бэкенда
        <input className="mt-1 w-full rounded-lg border px-3 py-2" value={apiUrl} onChange={(e) => setApiUrl(e.target.value)} placeholder={apiBase || 'пусто = тот же origin / прокси Vite'} />
      </label>
      {FIELDS.map(([key, label]) => (
        <label key={key} className="block text-sm">{label}
          <input className="mt-1 w-full rounded-lg border px-3 py-2" value={values[key] || ''} onChange={(e) => setValues({ ...values, [key]: e.target.value })} />
        </label>
      ))}
      <button type="button" onClick={save} className="rounded-lg bg-sky-600 px-4 py-2 text-white">Сохранить</button>

      <div className="border-t pt-4">
        <h3 className="font-semibold">Вход в Telegram</h3>
        <input className="mt-2 w-full rounded-lg border px-3 py-2" placeholder="Телефон" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <button type="button" className="mt-2 rounded-lg border px-3 py-2" onClick={async () => {
          await api('/api/telegram/code', { method: 'POST', body: JSON.stringify({ phone }) });
          setStatus('Код отправлен в Telegram.');
        }}>Получить код</button>
        <input className="mt-2 w-full rounded-lg border px-3 py-2" placeholder="Код" value={code} onChange={(e) => setCode(e.target.value)} />
        <input className="mt-2 w-full rounded-lg border px-3 py-2" placeholder="Пароль 2FA, если есть" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button type="button" className="mt-2 rounded-lg border px-3 py-2" onClick={async () => {
          const result = await api<{ ok: boolean; user?: string; need_password?: boolean }>('/api/telegram/confirm', { method: 'POST', body: JSON.stringify({ code, password }) });
          setStatus(result.need_password ? 'Нужен пароль 2FA.' : `Вошли как ${result.user || 'пользователь'}`);
        }}>Подтвердить</button>
      </div>
      {status && <p className="text-sm text-slate-700">{status}</p>}
    </div>
  );
}
