import type React from 'react';

interface Props {
  children: React.ReactNode;
  onClick?: () => void;
  variant?: 'primary' | 'secondary';
  className?: string;
  disabled?: boolean;
  type?: 'button' | 'submit' | 'reset';
}

export default function Button({
  children,
  onClick = () => {},
  variant = 'primary',
  className = '',
  disabled = false,
  type = 'button'
}: Props) {
  const baseStyles =
    'inline-flex items-center justify-center rounded-2xl px-6 py-3 font-semibold transition duration-200 disabled:opacity-40 disabled:cursor-not-allowed focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-950';
  const variantStyles =
    variant === 'primary'
      ? 'bg-indigo-500 text-white shadow-[0_10px_35px_rgba(99,102,241,0.4)] hover:-translate-y-0.5 hover:bg-indigo-400'
      : 'border border-white/20 text-slate-100 hover:border-white/60';

  return (
    <button
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`${baseStyles} ${variantStyles} ${className}`}
    >
      {children}
    </button>
  );
}
