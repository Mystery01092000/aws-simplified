import { useState } from 'react';
import { Button } from '../ui/Button';
import { useNavigate } from 'react-router-dom';
import { RoleWizard } from '../components/admin/RoleWizard';

const MOCK_ROLES = [
  { id: '1', name: 'admin', description: 'Full access', users: 2, cost: 0, color: 'var(--danger)', services: ['EC2', 'RDS', 'S3', 'IAM'] },
  { id: '2', name: 'web-team', description: 'Web servers', users: 3, cost: 412, color: 'var(--warning)', services: ['EC2', 'RDS', 'ALB'] },
  { id: '3', name: 'data-eng', description: 'Data pipelines', users: 2, cost: 230, color: 'var(--success)', services: ['S3', 'DynamoDB'] },
  { id: '4', name: 'ml-team', description: 'ML training', users: 1, cost: 200, color: 'var(--info)', services: ['EC2', 'S3'] },
];

export const AdminDashboard = () => {
  const navigate = useNavigate();
  const [showWizard, setShowWizard] = useState(false);

  return (
    <div style={{ padding: '40px', maxWidth: '1200px', margin: '0 auto', height: '100vh', overflowY: 'auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '40px' }}>
        <div>
          <h1 style={{ fontSize: '28px', letterSpacing: '-0.5px', marginBottom: '8px', color: 'var(--text-main)', display: 'flex', alignItems: 'center', gap: '12px' }}>
            ADMIN DASHBOARD
          </h1>
          <p style={{ color: 'var(--text-muted)', margin: 0, fontSize: '14px' }}>Overview of roles, permissions, and infrastructure costs across the organization.</p>
        </div>
        <div style={{ display: 'flex', gap: '16px' }}>
          <Button variant="ghost" onClick={() => navigate('/canvas')}>← Canvas</Button>
          <Button variant="primary" onClick={() => setShowWizard(true)}>+ New Role</Button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '24px', marginBottom: '48px' }}>
        <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border)', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column' }}>
          <span style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '16px' }}>Total Roles</span>
          <span style={{ fontSize: '48px', fontWeight: 'bold', color: 'var(--text-main)', lineHeight: 1 }}>4</span>
        </div>
        <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border)', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column' }}>
          <span style={{ color: 'var(--text-muted)', fontSize: '14px', marginBottom: '16px' }}>Total Deployed Resources</span>
          <span style={{ fontSize: '48px', fontWeight: 'bold', color: 'var(--text-main)', lineHeight: 1 }}>23</span>
        </div>
        <div style={{ background: 'var(--bg-surface)', border: '1px solid var(--primary)', borderRadius: '12px', padding: '24px', display: 'flex', flexDirection: 'column', boxShadow: '0 8px 32px rgba(255,153,0,0.1)' }}>
          <span style={{ color: 'var(--primary)', fontSize: '14px', marginBottom: '16px', fontWeight: 500 }}>Monthly Cost Estimate</span>
          <span style={{ fontSize: '48px', fontWeight: 'bold', color: 'var(--primary)', lineHeight: 1 }}>$842</span>
        </div>
      </div>

      <div>
        <h2 style={{ fontSize: '16px', letterSpacing: '1px', textTransform: 'uppercase', color: 'var(--text-muted)', marginBottom: '20px' }}>ROLES</h2>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {MOCK_ROLES.map(role => (
            <div key={role.id} style={{ 
              background: 'var(--bg-surface)', border: '1px solid var(--border)', borderRadius: '12px', padding: '20px 24px',
              display: 'flex', alignItems: 'center', justifyContent: 'space-between', transition: 'all 0.2s', cursor: 'pointer'
            }}
            onMouseOver={e => e.currentTarget.style.background = 'var(--bg-surface-elevated)'}
            onMouseOut={e => e.currentTarget.style.background = 'var(--bg-surface)'}
            >
              <div style={{ display: 'flex', alignItems: 'center', gap: '24px', width: '40%' }}>
                <span style={{ color: role.color, fontSize: '20px' }}>●</span>
                <div>
                  <div style={{ fontFamily: 'var(--font-mono)', fontSize: '15px', color: 'var(--text-main)', marginBottom: '4px', fontWeight: 500 }}>{role.name}</div>
                  <div style={{ color: 'var(--text-muted)', fontSize: '13px' }}>{role.description}</div>
                </div>
              </div>
              
              <div style={{ display: 'flex', gap: '8px', width: '30%', flexWrap: 'wrap' }}>
                {role.services.map(s => (
                  <span key={s} style={{ background: 'var(--bg-canvas)', border: '1px solid var(--border)', borderRadius: '4px', padding: '4px 8px', fontSize: '12px', color: 'var(--text-muted)' }}>
                    {s}
                  </span>
                ))}
              </div>

              <div style={{ width: '15%', color: 'var(--text-muted)', fontSize: '14px' }}>
                {role.users} users
              </div>

              <div style={{ width: '15%', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                <span style={{ fontFamily: 'var(--font-mono)', fontSize: '14px', color: role.cost > 0 ? 'var(--warning)' : 'var(--text-muted)' }}>
                  ${role.cost}/mo
                </span>
                <Button variant="ghost" size="sm">▶</Button>
              </div>
            </div>
          ))}
        </div>
      </div>

      {showWizard && <RoleWizard onClose={() => setShowWizard(false)} />}
    </div>
  );
};
