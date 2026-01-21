'use client';

import Link from 'next/link';

export default function AboutPage() {
  return (
    <main className="min-h-screen bg-[#F8F9FA] font-sans text-gray-900">
      <nav className="sticky top-0 bg-white/80 backdrop-blur-md border-b border-gray-200 z-50 px-6 py-4 flex justify-between items-center">
        <Link href="/" className="font-semibold text-lg tracking-tight">Accountability<span className="text-blue-600">.ai</span></Link>
        <div className="flex gap-4 text-sm font-medium">
          <Link href="/stats" className="text-gray-500 hover:text-gray-900">Stats & History</Link>
          <Link href="/about" className="text-blue-600">Mission</Link>
          <Link href="/contact" className="text-gray-500 hover:text-gray-900">Contact</Link>
        </div>
      </nav>

      <div className="max-w-3xl mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold mb-6 gemini-gradient-text">Our Mission</h1>
        <div className="bg-white p-8 rounded-3xl shadow-sm border border-gray-100 space-y-6 text-lg text-gray-700 leading-relaxed">
          <p>
            In an era where local governance decisions affect our daily lives more than ever, transparency is not just a privilege—it is a right.
          </p>
          <p>
            Our mission is to provide the citizens of <strong>Winkler</strong> and the <strong>RM of Stanley</strong> with an unparalleled tool for accessing, analyzing, and understanding the decisions made by their elected officials.
          </p>
          <p>
            We believe that by making meeting minutes searchable, voting records trackable, and historical context accessible, we empower the community to hold their leaders accountable and participate more fully in the democratic process.
          </p>
          <div className="pt-4 border-t border-gray-100">
            <strong className="block text-gray-900 mb-2">Key Goals:</strong>
            <ul className="list-disc pl-5 space-y-2 text-base">
              <li>Digitize and index 100% of available council records.</li>
              <li>Provide clear, data-driven insights into voting patterns.</li>
              <li>Remain neutral, factual, and user-centric.</li>
            </ul>
          </div>
        </div>
      </div>
    </main>
  );
}
