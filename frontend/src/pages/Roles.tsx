import { useState } from 'react';
import { Button } from '../ui/Button';
import { useNavigate } from 'react-router-dom';
import { Check } from 'lucide-react';

const MOCK_ROLES = [
  { id: 'admin', name: 'Admin', description: 'Full access + IAM mgmt', users: 2, color: 'var(--danger)' },
  { id: 'dev', name: 'Developer', description: 'Can create/edit infra', users: 5, color: 'var(--warning)' },
  { id: 'view', name: 'Viewer', description: 'Read-only view canvas', users: 3, color: 'var(--info)' },
];

export const Roles = () => {
  const navigate = useNavigate();
  const [selectedRole, setSelectedRole] = useState(MOCK_ROLES[1].id);
  const [isCreating, setIsCreating] = useState(false);

  // Form state
  const [roleName, setRoleName] = useState('Developer');
  const [accountId, setAccountId] = useState('123456789012');
  const [region, setRegion] = useState('us-east-1');
  
  const [policies, setPolicies] = useState([
    { name: 'AmazonEC2FullAccess', active: true },
    { name: 'AmazonRDSFullAccess', active: true },
    { name: 'IAMFullAccess', active: false },
  ]);

  const togglePolicy = (index: number) => {
    const newPol = [...policies];
    newPol[index].active = !newPol[index].active;
    setPolicies(newPol);
  };

  return (
    <div style={{ padding: '40px', maxWidth: '1200px', margin: '0 auto', height: '100vh', overflowY: 'auto' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '32px' }}>
        <div>
          <h1 style={{ fontSize: '24px', letterSpacing: '1px', marginBottom: '4px' }}>ROLE MANAGEMENT</h1>
          <p style={{ color: 'var(--text-muted)', margin: 0 }}>Configure access levels and AWS policies</p>
        </div>
        <div style={{ display: 'flex', gap: '16px' }}>
          <Button variant="ghost" onClick={() => navigate('/canvas')}>← Back to Canvas</Button>
          <Button variant="primary" onClick={() => { setIsCreating(true); setSelectedRole(''); }}>+ New Role</Button>
        </div>
      </div>

      <div style={{ display: 'flex', gap: '24px', marginBottom: '40px' }}>
        {MOCK_ROLES.map((role) => (
          <div 
            key={role.id} 
            style={{ 
              flex: 1, 
              background: selectedRole === role.id && !isCreating ? 'var(--bg-surface-elevated)' : 'var(--bg-surface)', 
              padding: '24px', 
              borderRadius: '8px', 
              border: `1px solid ${selectedRole === role.id && !isCreating ? 'var(--primary)' : 'var(--border)'}`,
              cursor: 'pointer',
              transition: 'all 0.2s',
              boxShadow: selectedRole === role.id && !isCreating ? 'var(--shadow-panel)' : 'none'
            }}
            onClick={() => { setSelectedRole(role.id); setIsCreating(false); setRoleName(role.name); }}
          >
            <h3 style={{ display: 'flex', alignItems: 'center', gap: '8px', margin: '0 0 12px 0' }}>
              <span style={{ color: role.color }}>●</span>
              {role.name}
            </h3>
            <p style={{ margin: '0 0 16px 0', fontSize: '14px' }}>{role.description}</p>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ color: 'var(--text-muted)', fontSize: '12px' }}>{role.users} active users</span>
              <Button variant={selectedRole === role.id && !isCreating ? 'primary' : 'secondary'} size="sm">
                {selectedRole === role.id && !isCreating ? 'Editing...' : 'Edit'}
              </Button>
            </div>
          </div>
        ))}
      </div>

      {(selectedRole || isCreating) && (
        <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border)', borderRadius: '12px', padding: '32px' }}>
          <h2 style={{ fontSize: '18px', marginBottom: '24px', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ color: 'var(--primary)' }}>⚙</span> ROLE EDITOR
          </h2>
          
          <div style={{ display: 'flex', flexDirection: 'column', gap: '24px', maxWidth: '600px' }}>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
              <label style={{ fontSize: '14px', color: 'var(--text-muted)' }}>Name</label>
              <input value={roleName} onChange={(e) => setRoleName(e.target.value)} style={{ fontSize: '16px' }} />
            </div>

            <div>
              <label style={{ fontSize: '14px', color: 'var(--text-muted)', display: 'block', marginBottom: '12px' }}>IAM Policies</label>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '12px', background: 'var(--bg-canvas)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border)' }}>
                {policies.map((policy, idx) => (
                  <label key={policy.name} style={{ display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer' }}>
                    <div 
                      onClick={() => togglePolicy(idx)}
                      style={{ 
                        width: '20px', 
                        height: '20px', 
                        borderRadius: '4px', 
                        border: `1px solid ${policy.active ? 'var(--primary)' : 'var(--text-muted)'}`,
                        background: policy.active ? 'var(--primary)' : 'transparent',
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        transition: 'all 0.2s'
                      }}
                    >
                      {policy.active && <Check size={14} color="#000" />}
                    </div>
                    <span style={{ fontFamily: 'var(--font-mono)', fontSize: '14px', color: policy.active ? 'var(--text-main)' : 'var(--text-muted)' }}>
                      {policy.name}
                    </span>
                  </label>
                ))}
                
                <Button variant="ghost" size="sm" style={{ marginTop: '8px', alignSelf: 'flex-start' }}>+ Add Custom Policy</Button>
              </div>
            </div>

            <div style={{ display: 'flex', gap: '16px' }}>
              <div style={{ flex: 2, display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <label style={{ fontSize: '14px', color: 'var(--text-muted)' }}>AWS Account ID</label>
                <input value={accountId} onChange={(e) => setAccountId(e.target.value)} style={{ fontFamily: 'var(--font-mono)' }} />
              </div>
              <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <label style={{ fontSize: '14px', color: 'var(--text-muted)' }}>Region</label>
                <select value={region} onChange={(e) => setRegion(e.target.value)}>
                  <option value="us-east-1">us-east-1</option>
                  <option value="us-west-2">us-west-2</option>
                  <option value="eu-central-1">eu-central-1</option>
                </select>
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '12px', marginTop: '16px', borderTop: '1px solid var(--border)', paddingTop: '24px' }}>
              <Button variant="ghost" onClick={() => { setIsCreating(false); setSelectedRole(''); }}>Cancel</Button>
              <Button variant="primary">Save Role Configuration</Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
