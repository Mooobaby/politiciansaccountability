'use client';

import { useState, useEffect } from 'react';
import { useParams } from 'next/navigation';

export default function MeetingPage() {
  const { id } = useParams();
  const [meeting, setMeeting] = useState<any>(null);
  const [analysis, setAnalysis] = useState<any>(null);
  const [chatQuery, setChatQuery] = useState('');
  const [chatResponse, setChatResponse] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!id) return;
    
    // Fetch Metadata
    fetch(`http://localhost:8000/meetings/${id}`)
      .then(res => res.json())
      .then(data => {
        setMeeting(data);
        
        // Fetch Analysis
        return fetch(`http://localhost:8000/meetings/${id}/analysis`);
      })
      .then(res => res.json())
      .then(data => setAnalysis(data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [id]);

  const handleChat = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!chatQuery) return;
    
    try {
      const res = await fetch('http://localhost:8000/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: chatQuery, meeting_id: id })
      });
      const data = await res.json();
      setChatResponse(data);
    } catch (e) {
      console.error(e);
    }
  };

  if (loading || !meeting) return <div className="p-8">Loading meeting data...</div>;

  // Determine file URL
  // If source is winkler, likely in winkler_minutes folder. 
  // API analysis endpoint handled finding the file, but for iframe we need direct URL.
  // The API mounting is at /files.
  // We need to guess the folder. 
  // Logic: if filename contains 'regular_meeting' and ends in .html -> usually stanley or recent winkler.
  // We can try to probe or just assume structure based on source.
  // Actually, we can assume: /files/stanley_minutes/filename OR /files/winkler_minutes/filename.
  // Let's try based on source from DB.
  const fileUrl = `http://localhost:8000/files/${meeting.source}_minutes/${meeting.filename}`;

  return (
    <main className="h-screen flex flex-col bg-gray-50 font-sans overflow-hidden">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center shadow-sm z-10">
        <div>
          <h1 className="text-xl font-bold text-gray-900">{meeting.title}</h1>
          <p className="text-sm text-gray-500">{meeting.date} • {meeting.source.toUpperCase()}</p>
        </div>
        <a href="/" className="text-blue-600 hover:text-blue-800 font-medium text-sm">
          &larr; Back to Search
        </a>
      </header>

      <div className="flex flex-1 overflow-hidden">
        {/* Left Sidebar: Analysis & Chat */}
        <aside className="w-1/3 min-w-[400px] bg-white border-r border-gray-200 overflow-y-auto p-6 flex flex-col gap-8">
          
          {/* Attendees */}
          <section>
            <h2 className="text-sm font-bold uppercase text-gray-400 mb-3 tracking-wide">Attendees</h2>
            <div className="bg-gray-50 rounded-lg p-4 border border-gray-100">
              {analysis?.attendees?.length > 0 ? (
                <ul className="space-y-2">
                  {analysis.attendees.map((name: string, i: number) => (
                    <li key={i} className="flex items-center gap-2 text-gray-700 text-sm">
                      <span className="w-2 h-2 rounded-full bg-green-400"></span>
                      {name}
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-gray-400 italic">No attendees detected.</p>
              )}
            </div>
          </section>

          {/* Resolutions */}
          <section>
            <h2 className="text-sm font-bold uppercase text-gray-400 mb-3 tracking-wide">Resolutions & Votes</h2>
            <div className="space-y-4">
              {analysis?.resolutions?.map((res: any, i: number) => (
                <div key={i} className="border border-gray-200 rounded-lg p-4 hover:border-blue-200 transition bg-white shadow-sm">
                  <div className="flex justify-between items-center mb-2">
                    <span className="font-mono text-xs font-bold bg-gray-100 px-2 py-1 rounded text-gray-600">
                      {res.id}
                    </span>
                    <span className={`text-xs font-bold px-2 py-1 rounded ${res.status === 'CARRIED' ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'}`}>
                      {res.status}
                    </span>
                  </div>
                  <p className="text-sm text-gray-600 mb-2">
                    <span className="font-semibold text-gray-800">Moved:</span> {res.mover || 'N/A'} <br/>
                    <span className="font-semibold text-gray-800">Seconded:</span> {res.seconder || 'N/A'}
                  </p>
                  {res.text && (
                    <p className="text-xs text-gray-500 italic border-l-2 border-gray-300 pl-2 mt-2">
                      "{res.text.substring(0, 150)}..."
                    </p>
                  )}
                </div>
              ))}
            </div>
          </section>

          {/* Chat Bot */}
          <section className="mt-auto border-t border-gray-200 pt-6">
            <h2 className="text-sm font-bold uppercase text-gray-400 mb-3 tracking-wide">Ask about this meeting</h2>
            
            {chatResponse && (
              <div className="bg-blue-50 p-4 rounded-lg mb-4 text-sm text-gray-700 border border-blue-100">
                <strong className="block text-blue-800 mb-1">Relevant Context:</strong>
                {chatResponse.context.map((ctx: string, i: number) => (
                  <p key={i} className="mb-2 last:mb-0 border-l-2 border-blue-300 pl-2">"...{ctx.substring(0, 200)}..."</p>
                ))}
              </div>
            )}

            <form onSubmit={handleChat} className="flex gap-2">
              <input 
                type="text" 
                className="flex-1 border border-gray-300 rounded px-3 py-2 text-sm focus:ring-2 focus:ring-blue-500 outline-none"
                placeholder="e.g. Who voted against the bylaw?"
                value={chatQuery}
                onChange={(e) => setChatQuery(e.target.value)}
              />
              <button 
                type="submit"
                className="bg-blue-600 text-white px-4 py-2 rounded text-sm font-bold hover:bg-blue-700"
              >
                Ask
              </button>
            </form>
          </section>

        </aside>

        {/* Right Content: Document Viewer */}
        <div className="flex-1 bg-gray-200 p-4 h-full">
          <div className="bg-white rounded-lg shadow-lg h-full overflow-hidden border border-gray-300">
            <iframe 
              src={fileUrl} 
              className="w-full h-full" 
              title="Meeting Document"
            />
          </div>
        </div>
      </div>
    </main>
  );
}
