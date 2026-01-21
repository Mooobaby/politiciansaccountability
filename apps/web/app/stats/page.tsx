'use client';

import { useState, useEffect } from 'react';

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
    <main className="min-h-screen bg-gray-50 p-8 font-sans">
      <div className="max-w-6xl mx-auto">
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-4xl font-bold text-gray-900">Politician Accountability</h1>
            <p className="text-gray-500">Activity and voting patterns for 2025</p>
          </div>
          <a href="/" className="text-blue-600 hover:underline">&larr; Back to Search</a>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {/* Member List */}
          <div className="md:col-span-1 space-y-4">
            <h2 className="text-sm font-bold uppercase text-gray-400 tracking-wide">Council Members</h2>
            {loading ? <p>Loading...</p> : (
              <div className="bg-white rounded-xl shadow-sm border border-gray-200 overflow-hidden">
                {stats.map((m) => (
                  <button
                    key={m.person_name}
                    onClick={() => selectMember(m.person_name)}
                    className={`w-full text-left p-4 hover:bg-blue-50 transition border-b border-gray-100 last:border-0 flex justify-between items-center ${selectedMember === m.person_name ? 'bg-blue-50 border-l-4 border-l-blue-600' : ''}`}
                  >
                    <span className="font-semibold text-gray-800">{m.person_name}</span>
                    <span className="text-xs bg-gray-100 px-2 py-1 rounded-full text-gray-600">{m.total_actions} actions</span>
                  </button>
                ))}
              </div>
            )}
          </div>

          {/* Timeline */}
          <div className="md:col-span-2">
            {selectedMember ? (
              <div className="space-y-6">
                <div className="bg-white p-6 rounded-xl shadow-sm border border-gray-200">
                  <h2 className="text-2xl font-bold text-gray-900 mb-1">{selectedMember}</h2>
                  <div className="flex gap-4 text-sm">
                    <span className="text-green-600 font-medium">Moved: {stats.find(s => s.person_name === selectedMember)?.moved}</span>
                    <span className="text-blue-600 font-medium">Seconded: {stats.find(s => s.person_name === selectedMember)?.seconded}</span>
                  </div>
                </div>

                <h3 className="text-sm font-bold uppercase text-gray-400 tracking-wide">Activity Timeline</h3>
                <div className="space-y-4">
                  {timeline.length > 0 ? timeline.map((item, i) => (
                    <div key={i} className="bg-white p-5 rounded-xl shadow-sm border border-gray-100 flex gap-4">
                      <div className="text-center min-w-[80px]">
                        <div className="text-xs font-bold text-gray-400 uppercase">{item.date.split('-')[1]}/{item.date.split('-')[2]}</div>
                        <div className="text-lg font-bold text-gray-800">{item.date.split('-')[0]}</div>
                      </div>
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <span className={`px-2 py-0.5 rounded text-[10px] font-bold uppercase ${item.vote_type === 'MOVED' ? 'bg-green-100 text-green-800' : 'bg-blue-100 text-blue-800'}`}>
                            {item.vote_type}
                          </span>
                          <a href={`/meeting/${item.meeting_id}`} className="text-xs text-gray-400 hover:underline">{item.title}</a>
                        </div>
                        <p className="text-gray-700 font-medium">{item.topic || 'General Motion'}</p>
                      </div>
                    </div>
                  )) : <p className="text-gray-400">Loading timeline...</p>}
                </div>
              </div>
            ) : (
              <div className="h-64 flex items-center justify-center border-2 border-dashed border-gray-200 rounded-xl text-gray-400">
                Select a member to view their voting record
              </div>
            )}
          </div>
        </div>
      </div>
    </main>
  );
}
