import { useEffect, useMemo, useState } from 'react';
import knowledgeBase from '../data/knowledgeBase.json';
import { api } from '../api';

interface Post {
  id: number;
  channel: string;
  message_id: number;
  kind: string;
  text: string;
  transcript: string;
  tags: string;
  url: string;
}

export default function KnowledgeTool() {
  const [query, setQuery] = useState('');
  const [section, setSection] = useState('all');
  const [posts, setPosts] = useState<Post[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    api<Post[]>('/api/posts')
      .then(setPosts)
      .catch(() => setError('Бэкенд не запущен — показаны только правила базы знаний.'));
  }, []);

  const sections = knowledgeBase.sections.filter((item) => section === 'all' || item.id === section);
  const filteredPosts = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return posts;
    return posts.filter((post) => `${post.text} ${post.transcript} ${post.tags}`.toLowerCase().includes(q));
  }, [posts, query]);

  return (
    <div className="space-y-6">
      <div className="rounded-xl border bg-white p-5">
        <input className="w-full rounded-lg border px-3 py-2" placeholder="Поиск по транскриптам и правилам" value={query} onChange={(e) => setQuery(e.target.value)} />
        <div className="mt-3 flex flex-wrap gap-2">
          <button type="button" onClick={() => setSection('all')} className={`rounded-lg border px-3 py-1 text-sm ${section === 'all' ? 'bg-sky-600 text-white' : ''}`}>Все</button>
          {knowledgeBase.sections.map((item) => (
            <button key={item.id} type="button" onClick={() => setSection(item.id)} className={`rounded-lg border px-3 py-1 text-sm ${section === item.id ? 'bg-sky-600 text-white' : ''}`}>{item.title}</button>
          ))}
        </div>
        {error && <p className="mt-3 text-sm text-amber-700">{error}</p>}
      </div>

      {sections.map((item) => (
        <section key={item.id}>
          <h2 className="mb-3 text-lg font-semibold">{item.title}</h2>
          <div className="grid gap-3 md:grid-cols-2">
            {item.items
              .filter((entry) => !query || `${entry.title} ${entry.content}`.toLowerCase().includes(query.toLowerCase()))
              .map((entry) => (
                <article key={entry.id} className="rounded-xl border bg-white p-4">
                  <h3 className="font-semibold">{entry.title}</h3>
                  <p className="mt-2 text-sm text-slate-700">{entry.content}</p>
                  <p className="mt-2 text-xs text-slate-400">{entry.tags.join(', ')}</p>
                </article>
              ))}
          </div>
        </section>
      ))}

      <section>
        <h2 className="mb-3 text-lg font-semibold">Транскрипты канала</h2>
        {filteredPosts.length === 0 ? <p className="text-sm text-slate-500">Пока нет загруженных постов.</p> : (
          <ul className="space-y-2">
            {filteredPosts.map((post) => (
              <li key={post.id} className="rounded-xl border bg-white p-4 text-sm">
                <p className="text-xs text-slate-500">{post.channel} · {post.kind} · {post.tags}</p>
                <p className="mt-1">{post.transcript || post.text}</p>
                {post.url && <a className="text-sky-700" href={post.url}>{post.url}</a>}
              </li>
            ))}
          </ul>
        )}
      </section>
    </div>
  );
}
