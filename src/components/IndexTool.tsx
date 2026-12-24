import { useState } from 'react';
import { api } from '../api';

export default function IndexTool() {
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  const run = async () => {
    setError('');
    setStatus('Режу чанки и считаю эмбеддинги…');
    try {
      const result = await api<{ chunks: number }>('/api/index', { method: 'POST' });
      setStatus(`Чанков в индексе: ${result.chunks}`);
    } catch (err) {
      setStatus('');
      setError(err instanceof Error ? err.message : 'Не удалось построить индекс');
    }
  };

  return (
    <div className="rounded-xl border bg-white p-6">
      <h2 className="text-2xl font-bold">Индексация</h2>
      <p className="mt-2 text-sm text-slate-600">Пост короче 1000 символов остаётся одним чанком. Длинные тексты режутся по 500–1000 символов с перекрытием.</p>
      <button type="button" onClick={run} className="mt-4 rounded-lg bg-sky-600 px-4 py-2 text-white">Пересобрать индекс</button>
      {status && <p className="mt-3 text-sm text-emerald-700">{status}</p>}
      {error && <p className="mt-3 text-sm text-rose-700">{error}</p>}
    </div>
  );
}
