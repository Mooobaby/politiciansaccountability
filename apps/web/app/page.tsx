'use client';

import { useState, useEffect } from 'react';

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

  // Initial fetch for browse mode
  useEffect(() => {
    fetchMeetings();
  }, []);

  const fetchMeetings = async (search = '') => {
    setLoading(true);
    try {
      const url = new URL('http://localhost:8000/meetings');
      if (search) url.searchParams.append('search', search);
      
      const res = await fetch(url.toString());
      const data = await res.json();
      setMeetings(data);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const performSemanticSearch = async () => {
    setLoading(true);
    try {
      const res = await fetch('http://localhost:8000/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query, limit: 10 }),
      });
      const data = await res.json();
      setRagResults(data);
    } catch (e) {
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
    <main className="min-h-screen bg-gray-50 p-8 font-sans">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-end mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900 mb-2">Council Archives</h1>
            <p className="text-gray-500">Search meetings from City of Winkler & RM of Stanley</p>
          </div>
          <a href="/stats" className="bg-white border border-gray-300 text-gray-700 px-4 py-2 rounded-lg font-medium hover:bg-gray-50 transition shadow-sm mb-2">
            View Accountability Stats &rarr;
          </a>
        </div>

        {/* Search Bar */}
        <form onSubmit={handleSearch} className="flex gap-2 mb-6">
          <input
            type="text"
            className="flex-1 p-4 rounded-lg border border-gray-300 shadow-sm focus:ring-2 focus:ring-blue-500 outline-none text-black"
            placeholder={mode === 'browse' ? "Search by keyword, date, or title..." : "Ask a question (e.g. 'What was decided about the water plant?')"}
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <button 
            type="submit"
            className="bg-blue-600 text-white px-8 py-4 rounded-lg font-semibold hover:bg-blue-700 transition shadow-sm"
          >
            Search
          </button>
        </form>

        {/* Tabs */}
        <div className="flex border-b border-gray-200 mb-6">
          <button
            onClick={() => setMode('browse')}
            className={`pb-4 px-4 font-medium ${mode === 'browse' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-500'}`}
          >
            Browse & Keyword Search
          </button>
          <button
            onClick={() => setMode('semantic')}
            className={`pb-4 px-4 font-medium ${mode === 'semantic' ? 'border-b-2 border-blue-600 text-blue-600' : 'text-gray-500'}`}
          >
            AI Semantic Search
          </button>
        </div>

        {/* Results */}
        {loading ? (
          <div className="text-center py-12 text-gray-500 animate-pulse">Searching archives...</div>
        ) : (
          <div className="space-y-4">
            {mode === 'browse' ? (
              // Browse Mode List
              meetings.length > 0 ? meetings.map((m) => (
                <div key={m.id} className="bg-white p-6 rounded-xl shadow-sm hover:shadow-md transition border border-gray-100 flex items-center justify-between">
                  <div>
                    <div className="flex items-center gap-2 mb-1">
                      <span className={`px-2 py-1 rounded text-xs font-bold uppercase ${m.source === 'winkler' ? 'bg-blue-100 text-blue-800' : 'bg-green-100 text-green-800'}`}>
                        {m.source}
                      </span>
                      <span className="text-gray-400 text-sm">{m.date || 'Unknown Date'}</span>
                    </div>
                    <a href={`/meeting/${m.id}`} className="hover:underline">
                      <h3 className="text-lg font-semibold text-gray-800">{m.title}</h3>
                    </a>
                    <div className="text-sm text-gray-500 mt-1">{m.filename}</div>
                  </div>
                  <div className="flex gap-4 mt-2">
                    <a 
                      href={`/meeting/${m.id}`} 
                      className="text-blue-600 hover:underline text-sm font-medium"
                    >
                      View Analysis &rarr;
                    </a>
                    <a 
                      href={`http://localhost:8000/files/${m.source}_minutes/${m.filename}`} 
                      target="_blank"
                      className="text-gray-600 hover:underline text-sm font-medium flex items-center gap-1"
                    >
                      <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M10 6H6a2 2 0 00-2 2v10a2 2 0 002 2h10a2 2 0 002-2v-4M14 4h6m0 0v6m0-6L10 14" /></svg>
                      Original Document
                    </a>
                  </div>
                </div>
              )) : <div className="text-center py-12 text-gray-400">No meetings found.</div>
            ) : (
              // Semantic Mode List
              ragResults.length > 0 ? ragResults.map((r, i) => (
                <div key={i} className="bg-white p-6 rounded-xl shadow-sm border border-blue-50">
                  <div className="flex justify-between items-start mb-2">
                    <span className="text-sm font-bold text-gray-400">{r.source} • Page {r.page} • {r.year}</span>
                    <span className="text-xs bg-gray-100 px-2 py-1 rounded text-gray-600">Relevance: {r.score.toFixed(2)}</span>
                  </div>
                  <p className="text-gray-700 leading-relaxed font-serif mb-3">"...{r.text}..."</p>
                  <div className="flex gap-4">
                     {/* For semantic results, source is filename */}
                     <a 
                      href={`http://localhost:8000/files/${r.source.includes('regular') ? 'stanley' : 'winkler'}_minutes/${r.source}`} 
                      target="_blank"
                      className="text-blue-600 hover:underline text-sm font-medium flex items-center gap-1"
                    >
                      Open Document
                    </a>
                  </div>
                </div>
              )) : <div className="text-center py-12 text-gray-400">No AI results found. Try a different question.</div>
            )}
          </div>
        )}
      </div>
    </main>
  );
}