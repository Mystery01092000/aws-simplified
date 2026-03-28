import { useState, useEffect, useRef } from 'react';
import { Button } from '../../ui/Button';

export const DeployPanel = ({ onClose }: { canvasId?: string, onClose: () => void }) => {
  const [logs, setLogs] = useState<string[]>([]);
  const [status, setStatus] = useState<'idle' | 'running' | 'success' | 'failed'>('idle');
  const logEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll logs
  useEffect(() => {
    logEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [logs]);

  const simulateDeploy = () => {
    setStatus('running');
    setLogs(['$ terraform apply', 'Terraform will perform the following actions:']);
    
    setTimeout(() => setLogs(l => [...l, '+ aws_vpc.main']), 800);
    setTimeout(() => setLogs(l => [...l, '+ aws_subnet.public_1']), 1600);
    setTimeout(() => setLogs(l => [...l, '+ aws_instance.web-server-01']), 2400);
    setTimeout(() => setLogs(l => [...l, 'aws_vpc.main: Creating...']), 3200);
    setTimeout(() => setLogs(l => [...l, 'aws_vpc.main: Creation complete after 3s [id=vpc-0a1b2c3d4e5f]']), 4500);
    setTimeout(() => {
      setLogs(l => [...l, 'Apply complete! Resources: 3 added, 0 changed, 0 destroyed.']);
      setStatus('success');
    }, 6000);
  };

  return (
    <div style={{
      width: '400px', height: '100%', background: 'var(--bg-surface-elevated)', borderLeft: '1px solid var(--border)',
      display: 'flex', flexDirection: 'column', position: 'absolute', right: 0, top: 0, zIndex: 100,
      boxShadow: '-4px 0 24px rgba(0,0,0,0.5)'
    }}>
      <div style={{ padding: '20px', borderBottom: '1px solid var(--border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <h2 style={{ fontSize: '18px', margin: 0, display: 'flex', alignItems: 'center', gap: '8px' }}>
          DEPLOYMENT
          {status === 'running' && <span style={{ width: '8px', height: '8px', borderRadius: '50%', background: 'var(--primary)', boxShadow: '0 0 8px var(--primary)', animation: 'pulse 1.5s infinite' }} />}
        </h2>
        <Button variant="ghost" size="sm" onClick={onClose}>✕</Button>
      </div>

      <div style={{ padding: '20px', flex: 1, overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '24px' }}>
        
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
            <span style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Terraform HCL Preview</span>
            <Button variant="ghost" size="sm">Copy</Button>
          </div>
          <div style={{ background: '#0D1117', padding: '16px', borderRadius: '8px', fontFamily: 'var(--font-mono)', fontSize: '13px', color: '#8b949e', border: '1px solid var(--border)' }}>
            <span style={{ color: '#ff7b72' }}>resource</span> <span style={{ color: '#a5d6ff' }}>"aws_instance" "web-server-01"</span> {'{\n'}
            {'  '}ami           = <span style={{ color: '#a5d6ff' }}>"ami-0c55b159cbfafe1f0"</span>{'\n'}
            {'  '}instance_type = <span style={{ color: '#a5d6ff' }}>"t3.medium"</span>{'\n'}
            {'  '}count         = <span style={{ color: '#79c0ff' }}>2</span>{'\n'}
            {'}'}
          </div>
        </div>

        <div style={{ display: 'flex', gap: '8px' }}>
          <Button variant="secondary" style={{ flex: 1 }}>Plan Changes</Button>
          <Button variant="primary" style={{ flex: 1 }} onClick={simulateDeploy} disabled={status === 'running'}>
            ▶ Run Config
          </Button>
        </div>

        <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
          <span style={{ fontSize: '12px', color: 'var(--text-muted)', marginBottom: '8px' }}>Deployment Log</span>
          <div style={{ 
            flex: 1, background: '#0D1117', padding: '16px', borderRadius: '8px', border: '1px solid var(--border)',
            fontFamily: 'var(--font-mono)', fontSize: '12px', color: '#c9d1d9', overflowY: 'auto'
          }}>
            {logs.map((log, i) => (
              <div key={i} style={{ marginBottom: '4px', opacity: 0.9 }}>
                {log.startsWith('+') ? <span style={{ color: '#3fb950' }}>{log}</span> : 
                 log.includes('complete') ? <span style={{ color: '#3fb950', fontWeight: 'bold' }}>{log}</span> : log}
              </div>
            ))}
            {status === 'running' && (
              <div style={{ color: 'var(--primary)', marginTop: '8px', animation: 'pulse 1.5s infinite' }}>▊</div>
            )}
            <div ref={logEndRef} />
          </div>
        </div>

      </div>
    </div>
  );
};
