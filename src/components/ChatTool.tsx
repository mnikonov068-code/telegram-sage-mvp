import { useState } from 'react';
import { api } from '../api';

interface Citation {
  quote: string;
  url?: string;
  timecode?: string | null;
  message_id?: number;
}

export default function ChatTool() {
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [citations, setCitations] = useState<Citation[]>([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const ask = async () => {
    setBusy(true);
    setError('');
    try {
      const result = await api<{ answer: string; citations: Citation[] }>('/api/chat', {
        method: 'POST',
        body: JSON.stringify({ question }),
      });
      setAnswer(result.answer);
      setCitations(result.citations || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Чат недоступен. Запустите бэкенд.');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div className="rounded-xl border bg-white p-6">
      <h2 className="text-2xl font-bold">Чат по каналу</h2>
      <textarea className="mt-4 w-full rounded-lg border px-3 py-2" rows={4} value={question} onChange={(e) => setQuestion(e.target.value)} placeholder="Что автор говорит про регулярность?" />
      <button type="button" disabled={!question.trim() || busy} onClick={ask} className="mt-3 rounded-lg bg-sky-600 px-4 py-2 text-white disabled:opacity-50">
        {busy ? 'Ищу…' : 'Спросить'}
      </button>
      {error && <p className="mt-3 text-sm text-rose-700">{error}</p>}
      {answer && <pre className="mt-4 whitespace-pre-wrap rounded-lg bg-slate-50 p-4 text-sm">{answer}</pre>}
      {citations.length > 0 && (
        <ul className="mt-4 space-y-2 text-sm">
          {citations.map((item) => (
            <li key={`${item.message_id}-${item.quote}`} className="rounded-lg border p-3">
              <p>{item.quote}</p>
              <p className="mt-1 text-xs text-slate-500">{item.url || `пост ${item.message_id}`} {item.timecode || ''}</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
