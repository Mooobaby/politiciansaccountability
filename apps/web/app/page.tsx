'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

type Meeting = {
  id: string;
  source: string;
  title: string;
  date: string;
  filename: string;
};

type SearchResult = {
  text: string;
  source: string;
  page: number;
  year: number;
  score: number;
};

export default function Home() {
  const [query, setQuery] = useState('');
  const [mode, setMode] = useState<'browse' | 'semantic'>('browse');
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [ragResults, setRagResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  // Initial fetch for browse mode
  useEffect(() => {
    fetchMeetings();
  }, []);

  const fetchMeetings = async (search = '') => {
    setLoading(true);
    setError('');
    try {
      const url = new URL('http://localhost:8000/meetings');
      if (search) url.searchParams.append('search', search);
      
      const res = await fetch(url.toString());
      if (!res.ok) throw new Error(`API Error: ${res.status}`);
      const data = await res.json();
      setMeetings(data);
    } catch (e) {
      setError('Failed to load meetings. Ensure the API is running.');
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const performSemanticSearch = async () => {
    setLoading(true);
    setError('');
    try {
      const res = await fetch('http://localhost:8000/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query, limit: 10 }),
      });
      if (!res.ok) throw new Error(`API Error: ${res.status}`);
      const data = await res.json();
      setRagResults(data);
    } catch (e) {
      setError('Search failed. The AI engine might be offline.');
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (mode === 'browse') {
      fetchMeetings(query);
    } else {
      performSemanticSearch();
    }
  };

  return (
    <main className="min-h-screen bg-[#F8F9FA] font-sans text-gray-900 flex flex-col">
      {/* Navigation */}
      <nav className="sticky top-0 bg-white/80 backdrop-blur-md border-b border-gray-200 z-50 px-6 py-4 flex justify-between items-center">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white font-bold">A</div>
          <span className="font-semibold text-lg tracking-tight">Accountability<span className="text-blue-600">.ai</span></span>
        </div>
        <div className="flex gap-4 text-sm font-medium">
          <button onClick={() => setMode('browse')} className={`${mode === 'browse' ? 'text-blue-600' : 'text-gray-500 hover:text-gray-900'}`}>Browse</button>
          <button onClick={() => setMode('semantic')} className={`${mode === 'semantic' ? 'text-blue-600' : 'text-gray-500 hover:text-gray-900'}`}>Ask AI</button>
          <Link href="/stats" className="text-gray-500 hover:text-gray-900">Stats & History</Link>
          <Link href="/about" className="text-gray-500 hover:text-gray-900">Mission</Link>
          <Link href="/contact" className="text-gray-500 hover:text-gray-900">Contact</Link>
        </div>
      </nav>

      {/* Hero / Search */}
      <div className="max-w-4xl mx-auto w-full pt-16 pb-8 px-4 text-center">
        <h1 className="text-4xl md:text-5xl font-bold mb-4 tracking-tight gemini-gradient-text pb-1">
          {mode === 'browse' ? 'Search the Archives' : 'Ask anything.'}
        </h1>
        <p className="text-gray-500 mb-8 text-lg">
          {mode === 'browse' 
            ? 'Access thousands of council records from Winkler & Stanley.' 
            : 'Powered by RAG technology to find exact quotes and context.'}
        </p>

        <form onSubmit={handleSearch} className="relative max-w-2xl mx-auto group">
          <div className="absolute inset-y-0 left-4 flex items-center pointer-events-none text-gray-400 group-focus-within:text-blue-500 transition-colors">
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" /></svg>
          </div>
          <input
            type="text"
            className="w-full pl-12 pr-4 py-4 bg-white border border-gray-200 rounded-full shadow-sm hover:shadow-md focus:shadow-lg focus:outline-none focus:ring-2 focus:ring-blue-100 focus:border-blue-500 transition-all text-lg"
            placeholder={mode === 'browse' ? "Filter by keywords (e.g. 'cannabis', 'zoning')..." : "What happened with the water treatment plant?"}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
        </form>
      </div>

      {/* Content Area */}
      <div className="flex-1 max-w-6xl mx-auto w-full px-4 pb-12">
        {error && (
          <div className="bg-red-50 border border-red-100 text-red-600 p-4 rounded-xl mb-6 text-center text-sm">
            {error}
          </div>
        )}

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1,2,3,4,5,6].map(i => (
              <div key={i} className="h-32 bg-gray-100 rounded-2xl animate-pulse"></div>
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-1 gap-4">
            {mode === 'browse' ? (
              // BROWSE GRID
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {meetings.map((m) => (
                  <Link href={`/meeting/${m.id}`} key={m.id} className="block group">
                    <div className="bg-white p-5 rounded-2xl border border-gray-100 gemini-card h-full flex flex-col">
                      <div className="flex justify-between items-start mb-3">
                        <span className={`px-2 py-1 rounded-md text-[10px] font-bold tracking-wider uppercase ${m.source === 'winkler' ? 'bg-blue-50 text-blue-700' : 'bg-green-50 text-green-700'}`}>
                          {m.source}
                        </span>
                        <span className="text-gray-400 text-xs font-mono">{m.date}</span>
                      </div>
                      <h3 className="font-semibold text-gray-800 mb-1 group-hover:text-blue-600 transition-colors line-clamp-2">
                        {m.title}
                      </h3>
                      <p className="text-xs text-gray-400 mt-auto truncate">{m.filename}</p>
                    </div>
                  </Link>
                ))}
              </div>
            ) : (
              // SEMANTIC LIST
              <div className="space-y-4 max-w-3xl mx-auto">
                {ragResults.map((r, i) => (
                  <div key={i} className="bg-white p-6 rounded-2xl border border-gray-100 shadow-sm hover:shadow-md transition">
                    <p className="text-gray-700 leading-relaxed mb-4 text-[15px] pl-4 border-l-4 border-indigo-100 italic">
                      "...{r.text}..."
                    </p>
                    <div className="flex justify-between items-center pt-4 border-t border-gray-50">
                      <div className="text-xs text-gray-500">
                        <span className="font-semibold text-gray-900">{r.source}</span>
                        <span className="mx-2">•</span>
                        Relevance: <span className="text-green-600 font-mono">{r.score.toFixed(2)}</span>
                      </div>
                      <a 
                        href={`http://localhost:8000/files/${r.source.includes('regular') ? 'stanley' : 'winkler'}_minutes/${r.source}`} 
                        target="_blank"
                        className="text-blue-600 hover:bg-blue-50 px-3 py-1.5 rounded-lg text-sm font-medium transition-colors"
                      >
                        Open Source
                      </a>
                    </div>
                  </div>
                ))}
              </div>
            )}
            
            {!loading && meetings.length === 0 && ragResults.length === 0 && !error && (
              <div className="text-center py-20">
                <div className="text-gray-300 text-6xl mb-4">📂</div>
                <p className="text-gray-500">No documents found.</p>
              </div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}
