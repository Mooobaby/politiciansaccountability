'use client';

import Link from 'next/link';

export default function FAQPage() {
  return (
    <main className="min-h-screen bg-[#F8F9FA] font-sans text-gray-900">
      <nav className="sticky top-0 bg-white/80 backdrop-blur-md border-b border-gray-200 z-50 px-6 py-4 flex justify-between items-center">
        <Link href="/" className="font-semibold text-lg tracking-tight">Accountability<span className="text-blue-600">.ai</span></Link>
        <div className="flex gap-4 text-sm font-medium">
          <Link href="/stats" className="text-gray-500 hover:text-gray-900">Stats & History</Link>
          <Link href="/faq" className="text-blue-600">FAQ</Link>
          <Link href="/contact" className="text-gray-500 hover:text-gray-900">Contact</Link>
        </div>
      </nav>

      <div className="max-w-3xl mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold mb-8 text-center">Frequently Asked Questions</h1>
        
        <div className="space-y-4">
          <details className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 group">
            <summary className="font-semibold text-lg cursor-pointer list-none flex justify-between items-center text-gray-800">
              Where does this data come from?
              <span className="text-gray-400 group-open:rotate-180 transition-transform">▼</span>
            </summary>
            <p className="mt-4 text-gray-600 leading-relaxed">
              All data is sourced directly from the official public archives of the City of Winkler and the RM of Stanley. We scrape, digitize, and index these PDF and HTML documents to make them searchable.
            </p>
          </details>

          <details className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 group">
            <summary className="font-semibold text-lg cursor-pointer list-none flex justify-between items-center text-gray-800">
              How far back do the records go?
              <span className="text-gray-400 group-open:rotate-180 transition-transform">▼</span>
            </summary>
            <div className="mt-4 text-gray-600 leading-relaxed">
              <ul className="list-disc pl-5">
                <li><strong>City of Winkler:</strong> 2011 to Present.</li>
                <li><strong>RM of Stanley:</strong> 2020 to Present.</li>
              </ul>
              <p className="mt-2 text-sm text-gray-400">Earlier records are currently only available physically at the Winkler Heritage Archives.</p>
            </div>
          </details>

          <details className="bg-white p-6 rounded-2xl shadow-sm border border-gray-100 group">
            <summary className="font-semibold text-lg cursor-pointer list-none flex justify-between items-center text-gray-800">
              Is this affiliated with the government?
              <span className="text-gray-400 group-open:rotate-180 transition-transform">▼</span>
            </summary>
            <p className="mt-4 text-gray-600 leading-relaxed">
              No. This is an independent citizen-led initiative designed to improve transparency and accessibility of public information.
            </p>
          </details>
        </div>
      </div>
    </main>
  );
}
