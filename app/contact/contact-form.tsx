"use client";

import { useState } from 'react';
import type { FormEvent } from 'react';
import { PROFILE } from '@/lib/site';

const REASONS = ['Research collaboration', 'Position', 'Talk or seminar', 'Student project', 'Something else'];

type Status = 'idle' | 'sending' | 'sent' | 'failed';
type Fields = { name: string; email: string; intent: string; message: string; website: string };

const EMPTY: Fields = { name: '', email: '', intent: REASONS[0], message: '', website: '' };

export function ContactForm() {
  const [f, setF] = useState<Fields>(EMPTY);
  const [errors, setErrors] = useState<Partial<Record<keyof Fields, string>>>({});
  const [status, setStatus] = useState<Status>('idle');

  const set = (k: keyof Fields) => (e: { target: { value: string } }) => {
    setF({ ...f, [k]: e.target.value });
    setErrors({ ...errors, [k]: undefined });
  };

  const submit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    const found: typeof errors = {};
    if (!f.name.trim()) found.name = 'Enter your name.';
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email)) found.email = 'Enter an email address I can reply to.';
    if (f.message.trim().length < 20) found.message = 'Write at least 20 characters.';
    setErrors(found);
    const first = Object.keys(found)[0];
    if (first) {
      e.currentTarget.querySelector<HTMLElement>(`#${first}`)?.focus();
      return;
    }
    setStatus('sending');
    try {
      const res = await fetch('/api/contact', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...f, subject: `${f.intent}, from ${f.name}` }),
      });
      if (!res.ok) throw new Error(String(res.status));
      setStatus('sent');
      setF(EMPTY);
    } catch {
      setStatus('failed');
    }
  };

  // If sending fails, the message is not lost: it opens in the visitor's own mail app.
  const mailto = `mailto:${PROFILE.email}?subject=${encodeURIComponent(`${f.intent}, from ${f.name}`)}&body=${encodeURIComponent(f.message)}`;

  const box = (bad?: string) =>
    `mt-1.5 w-full min-h-11 px-4 py-2.5 bg-bg border rounded-[var(--radius-md)] ${bad ? 'border-[#c2255c] dark:border-[#ff8fb1]' : 'border-border'}`;
  const err = (k: keyof Fields) =>
    errors[k] && <span id={`${k}-error`} className="block mt-1 text-sm text-[#b01e50] dark:text-[#ff8fb1]">{errors[k]}</span>;
  const aria = (k: keyof Fields) => ({ 'aria-invalid': Boolean(errors[k]), 'aria-describedby': errors[k] ? `${k}-error` : undefined });

  if (status === 'sent') {
    return (
      <div role="status">
        <h2 className="text-xl">Message sent</h2>
        <p className="mt-3">Thank you. I will reply to the address you gave.</p>
        <button type="button" className="btn mt-6" onClick={() => setStatus('idle')}>Write another message</button>
      </div>
    );
  }

  return (
    <form onSubmit={submit} noValidate className="space-y-5">
      <label className="block" htmlFor="name">
        Name
        <input id="name" autoComplete="name" value={f.name} onChange={set('name')} className={box(errors.name)} {...aria('name')} />
        {err('name')}
      </label>
      <label className="block" htmlFor="email">
        Email
        <input id="email" type="email" autoComplete="email" value={f.email} onChange={set('email')} className={box(errors.email)} {...aria('email')} />
        {err('email')}
      </label>
      <label className="block" htmlFor="intent">
        About
        <select id="intent" value={f.intent} onChange={set('intent')} className={box()}>
          {REASONS.map((r) => <option key={r}>{r}</option>)}
        </select>
      </label>
      <label className="block" htmlFor="message">
        Message
        <textarea id="message" rows={7} value={f.message} onChange={set('message')} className={box(errors.message)} {...aria('message')} />
        {err('message')}
      </label>
      {/* People never see this field; bots fill it in. */}
      <div className="sr-only" aria-hidden="true">
        <label>Website<input tabIndex={-1} autoComplete="off" value={f.website} onChange={set('website')} /></label>
      </div>
      {status === 'failed' && (
        <p role="alert" className="border-l-4 border-accent pl-4">
          The message was not sent. <a className="link" href={mailto}>Send it from your own email instead</a>; your
          text is already filled in.
        </p>
      )}
      <button type="submit" className="btn btn-primary" disabled={status === 'sending'}>
        {status === 'sending' ? 'Sending' : 'Send message'}
      </button>
    </form>
  );
}
