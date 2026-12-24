import { useState } from 'react';
import { BookOpen, Database, MessageCircle, Mic, Radio, Settings } from 'lucide-react';
import IngestTool from './components/IngestTool';
import TranscribeTool from './components/TranscribeTool';
import IndexTool from './components/IndexTool';
import ChatTool from './components/ChatTool';
import KnowledgeTool from './components/KnowledgeTool';
import SettingsTool from './components/SettingsTool';

type Tab = 'ingest' | 'transcribe' | 'index' | 'chat' | 'knowledge' | 'settings';

const TABS: { id: Tab; label: string; icon: typeof Radio }[] = [
  { id: 'ingest', label: 'Канал', icon: Radio },
  { id: 'transcribe', label: 'Транскрипт', icon: Mic },
  { id: 'index', label: 'Индекс', icon: Database },
  { id: 'chat', label: 'Чат', icon: MessageCircle },
  { id: 'knowledge', label: 'База', icon: BookOpen },
  { id: 'settings', label: 'Настройки', icon: Settings },
];

export default function App() {
  const [tab, setTab] = useState<Tab>('chat');

  return (
    <div className="min-h-screen bg-gradient-to-br from-sky-50 via-white to-slate-50">
      <header className="border-b bg-white/90 backdrop-blur">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <div>
            <h1 className="text-xl font-bold">Telegram-мудрец</h1>
            <p className="text-xs text-slate-500">Ответы по закрытому каналу, только с цитатами</p>
          </div>
        </div>
      </header>
      <nav className="border-b bg-white">
        <div className="mx-auto flex max-w-6xl gap-1 overflow-x-auto px-4">
          {TABS.map((item) => {
            const Icon = item.icon;
            const active = tab === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => setTab(item.id)}
                className={`flex shrink-0 items-center gap-2 border-b-2 px-4 py-3 text-sm font-medium ${
                  active ? 'border-sky-600 text-sky-700' : 'border-transparent text-slate-500'
                }`}
              >
                <Icon className="h-4 w-4" />
                {item.label}
              </button>
            );
          })}
        </div>
      </nav>
      <main className="mx-auto max-w-6xl px-4 py-8">
        {tab === 'ingest' && <IngestTool />}
        {tab === 'transcribe' && <TranscribeTool />}
        {tab === 'index' && <IndexTool />}
        {tab === 'chat' && <ChatTool />}
        {tab === 'knowledge' && <KnowledgeTool />}
        {tab === 'settings' && <SettingsTool />}
      </main>
    </div>
  );
}
