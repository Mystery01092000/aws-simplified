import React from 'react';
import { tokens } from './design-tokens';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  fullWidth?: boolean;
}

export const Button: React.FC<ButtonProps> = ({ 
  children, 
  variant = 'primary', 
  size = 'md', 
  fullWidth = false,
  style,
  ...props 
}) => {
  const baseStyle: React.CSSProperties = {
    display: 'inline-flex',
    alignItems: 'center',
    justifyContent: 'center',
    gap: '8px',
    borderRadius: tokens.borderRadius.sm,
    fontWeight: 500,
    transition: 'all 0.2s ease',
    width: fullWidth ? '100%' : 'auto',
  };

  const variantStyles: Record<string, React.CSSProperties> = {
    primary: {
      backgroundColor: tokens.colors.primary,
      color: '#000',
      border: 'none',
    },
    secondary: {
      backgroundColor: 'transparent',
      color: tokens.colors.primary,
      border: `1px solid ${tokens.colors.primary}`,
    },
    danger: {
      backgroundColor: 'transparent',
      color: tokens.colors.danger,
      border: `1px solid ${tokens.colors.danger}`,
    },
    ghost: {
      backgroundColor: 'transparent',
      color: '#8B949E',
      border: 'none',
    }
  };

  const sizeStyles: Record<string, React.CSSProperties> = {
    sm: { height: '28px', padding: '0 12px', fontSize: '12px' },
    md: { height: '36px', padding: '0 16px', fontSize: '14px' },
    lg: { height: '44px', padding: '0 20px', fontSize: '16px' },
  };

  return (
    <button 
      style={{ ...baseStyle, ...variantStyles[variant], ...sizeStyles[size], ...style }} 
      {...props}
    >
      {children}
    </button>
  );
};
