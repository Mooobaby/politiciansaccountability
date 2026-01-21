'use client';

import { useState } from 'react';
import Link from 'next/link';

export default function ContactPage() {
  const [status, setStatus] = useState<'idle' | 'submitting' | 'success'>('idle');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    setStatus('submitting');
    // Mock submission
    setTimeout(() => {
      setStatus('success');
      // In a real app, this would POST to an API route that uses Nodemailer/SendGrid
      console.log("Form submitted to matthew.t.douglas@gmail.com"); 
    }, 1500);
  };

  return (
    <main className="min-h-screen bg-[#F8F9FA] font-sans text-gray-900">
      <nav className="sticky top-0 bg-white/80 backdrop-blur-md border-b border-gray-200 z-50 px-6 py-4 flex justify-between items-center">
        <Link href="/" className="font-semibold text-lg tracking-tight">Accountability<span className="text-blue-600">.ai</span></Link>
        <div className="flex gap-4 text-sm font-medium">
          <Link href="/stats" className="text-gray-500 hover:text-gray-900">Stats & History</Link>
          <Link href="/about" className="text-gray-500 hover:text-gray-900">Mission</Link>
          <Link href="/contact" className="text-blue-600">Contact</Link>
        </div>
      </nav>

      <div className="max-w-xl mx-auto px-4 py-16">
        <h1 className="text-4xl font-bold mb-2 text-center">Contact Us</h1>
        <p className="text-gray-500 text-center mb-8">Have questions or found a bug? Let us know.</p>

        {status === 'success' ? (
          <div className="bg-green-50 border border-green-200 rounded-2xl p-8 text-center animate-in fade-in zoom-in duration-300">
            <div className="text-4xl mb-4">✅</div>
            <h3 className="text-xl font-bold text-gray-900 mb-2">Message Sent!</h3>
            <p className="text-gray-600">Thank you for reaching out. We will get back to you shortly.</p>
            <button onClick={() => setStatus('idle')} className="mt-6 text-blue-600 font-medium hover:underline">Send another</button>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="bg-white p-8 rounded-3xl shadow-lg border border-gray-100 space-y-6">
            <div>
              <label htmlFor="name" className="block text-sm font-bold text-gray-700 mb-2 uppercase tracking-wide">Name</label>
              <input type="text" id="name" required className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none transition" />
            </div>
            
            <div>
              <label htmlFor="email" className="block text-sm font-bold text-gray-700 mb-2 uppercase tracking-wide">Email</label>
              <input type="email" id="email" required className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none transition" />
            </div>

            <div>
              <label htmlFor="message" className="block text-sm font-bold text-gray-700 mb-2 uppercase tracking-wide">Message</label>
              <textarea id="message" rows={5} required className="w-full p-3 bg-gray-50 border border-gray-200 rounded-xl focus:ring-2 focus:ring-blue-500 outline-none transition"></textarea>
            </div>

            <button 
              type="submit" 
              disabled={status === 'submitting'}
              className="w-full bg-blue-600 text-white font-bold py-4 rounded-xl hover:bg-blue-700 transition shadow-md disabled:opacity-50 flex justify-center items-center gap-2"
            >
              {status === 'submitting' ? 'Sending...' : 'Send Message'}
            </button>
          </form>
        )}
      </div>
    </main>
  );
}
