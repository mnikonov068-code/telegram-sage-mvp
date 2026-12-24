import { useState } from 'react';
import { api } from '../api';

export default function IngestTool() {
  const [channel, setChannel] = useState('');
  const [limit, setLimit] = useState(200);
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  const run = async (demo = false) => {
    setError('');
    setStatus(demo ? 'Загружаю демо…' : 'Читаю канал…');
    try {
      const result = demo
        ? await api<{ saved: number }>('/api/demo', { method: 'POST', body: JSON.stringify({ channel: channel || 'demo' }) })
        : await api<{ saved: number }>('/api/ingest', { method: 'POST', body: JSON.stringify({ channel, limit }) });
      setStatus(`Сохранено постов: ${result.saved}`);
    } catch (err) {
      setStatus('');
      setError(err instanceof Error ? err.message : 'Не удалось прочитать канал');
    }
  };

  return (
    <div className="rounded-xl border bg-white p-6">
      <h2 className="text-2xl font-bold">Загрузка канала</h2>
      <p className="mt-2 text-sm text-slate-600">Userbot читает посты вашего аккаунта: текст, голосовые, видео и кружки.</p>
      <label className="mt-4 block text-sm">Канал (@name или id)
        <input className="mt-1 w-full rounded-lg border px-3 py-2" value={channel} onChange={(e) => setChannel(e.target.value)} placeholder="@private_channel" />
      </label>
      <label className="mt-3 block text-sm">Лимит постов
        <input type="number" className="mt-1 w-full rounded-lg border px-3 py-2" value={limit} onChange={(e) => setLimit(Number(e.target.value))} />
      </label>
      <div className="mt-4 flex gap-2">
        <button type="button" onClick={() => run(false)} className="rounded-lg bg-sky-600 px-4 py-2 text-white">Читать канал</button>
        <button type="button" onClick={() => run(true)} className="rounded-lg border px-4 py-2">Демо без Telegram</button>
      </div>
      {status && <p className="mt-3 text-sm text-emerald-700">{status}</p>}
      {error && <p className="mt-3 text-sm text-rose-700">{error}</p>}
    </div>
  );
}
