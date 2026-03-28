import React from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../ui/Button';

export const Login = () => {
  const navigate = useNavigate();

  const handleLogin = (e: React.FormEvent) => {
    e.preventDefault();
    // Simulate login and go to canvas
    navigate('/canvas');
  };

  return (
    <div className="flex h-screen w-full">
      <div 
        className="flex-1 flex flex-col justify-center p-12"
        style={{ background: 'linear-gradient(to bottom right, var(--bg-canvas), var(--bg-surface-elevated))' }}
      >
        <h1 style={{ fontSize: '3rem', fontWeight: 700, margin: 0 }}>CloudForge</h1>
        <p style={{ fontSize: '1.25rem', color: 'var(--text-muted)' }}>Manage your infrastructure visually</p>
      </div>
      
      <div className="flex-1 flex flex-col justify-center items-center p-12" style={{ background: 'var(--bg-surface)' }}>
        <div style={{ width: '100%', maxWidth: '400px' }}>
          <h2>Welcome back</h2>
          <p style={{ color: 'var(--text-muted)', marginBottom: '2rem' }}>Sign in to continue</p>
          
          <form onSubmit={handleLogin} style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <label style={{ fontSize: '14px' }}>Email</label>
              <input type="email" placeholder="admin@cloudforge.app" required style={{ width: '100%' }} />
            </div>
            
            <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
              <label style={{ fontSize: '14px' }}>Password</label>
              <input type="password" placeholder="••••••••" required style={{ width: '100%' }} />
            </div>

            <div style={{ margin: '16px 0' }}>
              <label style={{ fontSize: '14px', display: 'block', marginBottom: '8px' }}>Your Role:</label>
              <div style={{ display: 'flex', gap: '16px' }}>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '14px' }}>
                  <input type="radio" name="role" value="admin" defaultChecked /> Admin
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '14px' }}>
                  <input type="radio" name="role" value="developer" /> Developer
                </label>
                <label style={{ display: 'flex', alignItems: 'center', gap: '4px', fontSize: '14px' }}>
                  <input type="radio" name="role" value="viewer" /> Viewer
                </label>
              </div>
            </div>

            <Button type="submit" variant="primary" size="lg" fullWidth>Sign In</Button>
          </form>
        </div>
      </div>
    </div>
  );
};
