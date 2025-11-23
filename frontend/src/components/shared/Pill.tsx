import type React from 'react';

interface Props {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'accent';
}

export default function Pill({ children, variant = 'primary' }: Props) {
  const styles = {
    primary: 'bg-blue-100 text-blue-800',
    secondary: 'bg-gray-100 text-gray-700',
    accent: 'bg-green-100 text-green-800',
  };

  return (
    <span className={`px-3 py-1 rounded-full text-sm font-medium ${styles[variant]}`}>
      {children}
    </span>
  );
}
