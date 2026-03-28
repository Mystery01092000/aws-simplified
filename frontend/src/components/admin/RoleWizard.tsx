import { useState } from 'react';
import { Button } from '../../ui/Button';
import { AWS_SERVICES } from '../../config/aws-icons';

export const RoleWizard = ({ onClose }: { onClose: () => void }) => {
  const [step] = useState(2);
  const [selectedServices, setSelectedServices] = useState<Record<string, boolean>>({ EC2: true, S3: true, RDS: true });

  const toggleService = (id: string) => setSelectedServices(s => ({ ...s, [id]: !s[id] }));

  // Group services
  const categories: Record<string, any[]> = {};
  Object.values(AWS_SERVICES).forEach(s => {
    if (!categories[s.category]) categories[s.category] = [];
    categories[s.category].push(s);
  });

  return (
    <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', backdropFilter: 'blur(8px)', zIndex: 1000, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
      <div style={{ background: 'var(--bg-surface-elevated)', border: '1px solid var(--border)', borderRadius: '16px', width: '800px', maxWidth: '90vw', maxHeight: '90vh', display: 'flex', flexDirection: 'column', boxShadow: '0 24px 48px rgba(0,0,0,0.5)' }}>
        
        {/* Header & Steps */}
        <div style={{ padding: '32px 32px 16px', borderBottom: '1px solid var(--border)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '24px' }}>
            <h2 style={{ margin: 0, fontSize: '20px' }}>CREATE ROLE</h2>
            <Button variant="ghost" size="sm" onClick={onClose}>✕</Button>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '14px' }}>
            <span style={{ color: step >= 1 ? 'var(--primary)' : '' }}>● Step 1</span> ───
            <span style={{ color: step >= 2 ? 'var(--primary)' : '' }}>● Step 2</span> ───
            <span style={{ color: step >= 3 ? 'var(--primary)' : '' }}>○ Step 3</span> ───
            <span style={{ color: step >= 4 ? 'var(--primary)' : '' }}>○ Step 4</span>
          </div>
          <p style={{ marginTop: '16px', color: 'var(--text-main)', fontSize: '18px' }}>Assign Services</p>
          <p style={{ margin: '4px 0 0', color: 'var(--text-muted)', fontSize: '14px' }}>Select which AWS services this role can create and manage. The IAM policy will be auto-generated.</p>
        </div>

        {/* Content - Step 2 Grid */}
        <div style={{ padding: '32px', overflowY: 'auto', flex: 1 }}>
          {Object.entries(categories).map(([category, services]) => (
            <div key={category} style={{ marginBottom: '24px' }}>
              <h4 style={{ fontSize: '12px', letterSpacing: '1px', color: 'var(--text-muted)', textTransform: 'uppercase', marginBottom: '12px' }}>{category}</h4>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '16px' }}>
                {services.map(s => {
                  const isSelected = selectedServices[s.name];
                  return (
                    <div 
                      key={s.name}
                      onClick={() => toggleService(s.name)}
                      style={{
                        padding: '16px', borderRadius: '8px', border: `1px solid ${isSelected ? 'var(--primary)' : 'var(--border)'}`,
                        background: isSelected ? 'rgba(255,153,0,0.05)' : 'var(--bg-surface)',
                        display: 'flex', alignItems: 'center', gap: '12px', cursor: 'pointer', transition: 'all 0.2s',
                        boxShadow: isSelected ? '0 0 0 1px var(--primary), 0 4px 12px rgba(255,153,0,0.1)' : 'none'
                      }}
                    >
                      <div style={{ 
                        width: '18px', height: '18px', borderRadius: '4px', border: `1px solid ${isSelected ? 'var(--primary)' : 'var(--text-muted)'}`,
                        background: isSelected ? 'var(--primary)' : 'transparent', display: 'flex', alignItems: 'center', justifyContent: 'center'
                      }}>
                        {isSelected && <span style={{ color: '#000', fontSize: '12px', fontWeight: 'bold' }}>✓</span>}
                      </div>
                      <span style={{ color: s.color }}>●</span>
                      <span style={{ fontSize: '14px', fontWeight: 500 }}>{s.name}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>

        {/* Footer */}
        <div style={{ padding: '24px 32px', borderTop: '1px solid var(--border)', background: 'var(--bg-surface)' }}>
          <div style={{ background: 'var(--bg-canvas)', padding: '16px', borderRadius: '8px', border: '1px solid var(--border)', marginBottom: '24px', fontSize: '14px', display: 'flex', justifyContent: 'space-between' }}>
            <div>
              <div style={{ color: 'var(--text-muted)', marginBottom: '4px' }}>Selected: {Object.keys(selectedServices).filter(k => selectedServices[k]).join(', ')}</div>
              <div>IAM actions that will be granted: <span style={{ color: 'var(--text-main)', fontWeight: 'bold' }}>73</span></div>
            </div>
            <div style={{ textAlign: 'right' }}>
              <div style={{ color: 'var(--text-muted)', marginBottom: '4px' }}>Est. cost range</div>
              <div style={{ color: 'var(--text-main)', fontWeight: 'bold' }}>Depends on usage</div>
            </div>
          </div>
          <div style={{ display: 'flex', justifyContent: 'space-between' }}>
            <Button variant="ghost">← Back</Button>
            <Button variant="primary">Next: View Policy →</Button>
          </div>
        </div>

      </div>
    </div>
  );
};
