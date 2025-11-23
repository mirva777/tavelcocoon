import type React from 'react';

interface Props {
  children: React.ReactNode;
  className?: string;
}

export default function Card({ children, className = '' }: Props) {
  return (
    <div
      className={`rounded-3xl border border-white/10 bg-slate-900/70 p-6 shadow-[0_25px_80px_rgba(2,6,23,0.55)] ${className}`}
    >
      {children}
    </div>
  );
}
