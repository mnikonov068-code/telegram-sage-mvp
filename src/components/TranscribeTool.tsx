import { useState } from 'react';
import { api } from '../api';

export default function TranscribeTool() {
  const [status, setStatus] = useState('');
  const [error, setError] = useState('');

  const run = async () => {
    setError('');
    setStatus('Транскрибирую медиа…');
    try {
      const result = await api<{ transcribed: number }>('/api/transcribe', { method: 'POST' });
      setStatus(`Готово: ${result.transcribed}`);
    } catch (err) {
      setStatus('');
      setError(err instanceof Error ? err.message : 'Ошибка транскрибации');
    }
  };

  return (
    <div className="rounded-xl border bg-white p-6">
      <h2 className="text-2xl font-bold">Транскрибация</h2>
      <p className="mt-2 text-sm text-slate-600">Голос, видео и кружки превращаются в текст с тайм-кодом. Нужен Whisper API или локальный faster-whisper.</p>
      <button type="button" onClick={run} className="mt-4 rounded-lg bg-sky-600 px-4 py-2 text-white">Запустить</button>
      {status && <p className="mt-3 text-sm text-emerald-700">{status}</p>}
      {error && <p className="mt-3 text-sm text-rose-700">{error}</p>}
    </div>
  );
}
