'use client';

import { useState, useEffect } from 'react';
import Link from 'next/link';

type MemberStat = {
  person_name: string;
  total_actions: number;
  moved: number;
  seconded: number;
};

type TimelineItem = {
  vote_type: string;
  topic: string;
  date: string;
  title: string;
  meeting_id: string;
};

export default function StatsPage() {
  const [stats, setStats] = useState<MemberStat[]>([]);
  const [selectedMember, setSelectedMember] = useState<string | null>(null);
  const [timeline, setTimeline] = useState<TimelineItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('http://localhost:8000/stats/members')
      .then(res => res.json())
      .then(data => setStats(data))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, []);

  const selectMember = (name: string) => {
    setSelectedMember(name);
    setTimeline([]);
    fetch(`http://localhost:8000/stats/member/${encodeURIComponent(name)}`)
      .then(res => res.json())
      .then(data => setTimeline(data))
      .catch(err => console.error(err));
  };

  return (
    <main className="min-h-screen bg-[#F8F9FA] font-sans text-gray-900">
      {/* Nav */}
      <nav className="sticky top-0 bg-white/80 backdrop-blur-md border-b border-gray-200 z-50 px-6 py-4 flex justify-between items-center mb-8">
        <Link href="/" className="flex items-center gap-2 group">
          <div className="w-8 h-8 bg-gray-100 rounded-lg flex items-center justify-center text-gray-500 group-hover:bg-blue-600 group-hover:text-white transition-colors">←</div>
          <span className="font-semibold text-lg tracking-tight">Back to Search</span>
        </Link>
        <span className="text-gray-400 text-sm font-medium uppercase tracking-widest">Accountability Dashboard 2025</span>
      </nav>

      <div className="max-w-7xl mx-auto px-4">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
          
          {/* Member List */}
          <div className="lg:col-span-4 space-y-4">
            <h2 className="text-xs font-bold uppercase text-gray-400 tracking-wider pl-2">Council Members</h2>
            {loading ? <div className="h-64 bg-white rounded-2xl animate-pulse"/> : (
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 overflow-hidden">
                {stats.map((m) => (
                  <button
                    key={m.person_name}
                    onClick={() => selectMember(m.person_name)}
                    className={`w-full text-left p-4 hover:bg-gray-50 transition border-b border-gray-50 last:border-0 flex justify-between items-center group ${selectedMember === m.person_name ? 'bg-blue-50/50' : ''}`}
                  >
                    <div>
                      <span className={`block font-semibold ${selectedMember === m.person_name ? 'text-blue-700' : 'text-gray-700'}`}>{m.person_name}</span>
                      <span className="text-xs text-gray-400 font-mono">2025 Activity</span>
                    </div>
                    <span className={`text-xs font-bold px-3 py-1 rounded-full ${selectedMember === m.person_name ? 'bg-blue-100 text-blue-700' : 'bg-gray-100 text-gray-600 group-hover:bg-gray-200'}`}>
                      {m.total_actions}
                    </span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Timeline */}
          <div className="lg:col-span-8">
            {selectedMember ? (
              <div className="space-y-6">
                <div className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 flex justify-between items-center">
                  <div>
                    <h2 className="text-3xl font-bold text-gray-900 mb-2">{selectedMember}</h2>
                    <p className="text-gray-500">Voting Record & Motions</p>
                  </div>
                  <div className="flex gap-6">
                    <div className="text-center">
                      <div className="text-2xl font-bold text-green-600">{stats.find(s => s.person_name === selectedMember)?.moved}</div>
                      <div className="text-xs text-gray-400 uppercase tracking-wide">Moved</div>
                    </div>
                    <div className="text-center">
                      <div className="text-2xl font-bold text-blue-600">{stats.find(s => s.person_name === selectedMember)?.seconded}</div>
                      <div className="text-xs text-gray-400 uppercase tracking-wide">Seconded</div>
                    </div>
                  </div>
                </div>

                <div className="space-y-4">
                  {timeline.length > 0 ? timeline.map((item, i) => (
                    <div key={i} className="bg-white p-5 rounded-2xl shadow-sm border border-gray-100 hover:shadow-md transition flex gap-5 items-start">
                      <div className="text-center min-w-[70px] pt-1">
                        <div className="text-xs font-bold text-gray-400 uppercase">{item.date.split('-')[1]} / {item.date.split('-')[2]}</div>
                        <div className="text-xl font-bold text-gray-300">{item.date.split('-')[0]}</div>
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-3 mb-2">
                          <span className={`px-2 py-1 rounded-md text-[10px] font-bold tracking-wider uppercase ${item.vote_type === 'MOVED' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'}`}>
                            {item.vote_type}
                          </span>
                          <Link href={`/meeting/${item.meeting_id}`} className="text-xs font-medium text-gray-400 hover:text-blue-600 transition-colors">
                            {item.title} &rarr;
                          </Link>
                        </div>
                        <p className="text-gray-800 font-medium leading-relaxed">
                          {item.topic || <span className="italic text-gray-400">General Motion</span>}
                        </p>
                      </div>
                    </div>
                  )) : <div className="text-center py-12 text-gray-400">No activity recorded for this period.</div>}
                </div>
              </div>
            ) : (
              <div className="h-full flex flex-col items-center justify-center border-2 border-dashed border-gray-200 rounded-3xl text-gray-400 min-h-[400px]">
                <div className="text-4xl mb-4">👋</div>
                <p>Select a council member to view their record.</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}