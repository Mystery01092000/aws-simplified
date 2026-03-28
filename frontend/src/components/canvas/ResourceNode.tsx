import { Handle, Position } from '@xyflow/react';
import { AWS_SERVICES, SERVICE_BY_RESOURCE_TYPE } from '../../config/aws-icons';
import { Server } from 'lucide-react';

const FALLBACK_SERVICE = { ...AWS_SERVICES.EC2, icon: Server };

export const ResourceNode = ({ data, selected }: { data: any; selected: boolean }) => {
  // Look up by resourceType first (preferred), then legacy serviceId
  const service =
    SERVICE_BY_RESOURCE_TYPE[data.resourceType?.toUpperCase?.()] ||
    Object.values(AWS_SERVICES).find(s => s.id === data.serviceId) ||
    FALLBACK_SERVICE;

  const Icon = service.icon;

  return (
    <div
      style={{
        background: 'var(--bg-surface)',
        border: `2px solid ${selected ? 'var(--border-focus)' : 'var(--border)'}`,
        borderRadius: '8px',
        padding: '12px',
        width: '120px',
        textAlign: 'center',
        boxShadow: selected
          ? '0 8px 32px rgba(255,153,0,0.3)'
          : '0 4px 16px rgba(0,0,0,0.4)',
        transition: 'all 0.2s',
        color: 'var(--text-main)',
      }}
    >
      <Handle type="target" position={Position.Top} style={{ background: 'var(--text-muted)' }} />

      {/* Service icon */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'center',
          marginBottom: '8px',
        }}
      >
        <div
          style={{
            width: '36px',
            height: '36px',
            borderRadius: '6px',
            background: `${service.color}18`,
            border: `1px solid ${service.color}40`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <Icon size={20} color={service.color} />
        </div>
      </div>

      {/* Label */}
      <div
        style={{
          fontSize: '12px',
          fontWeight: 'bold',
          overflow: 'hidden',
          textOverflow: 'ellipsis',
          whiteSpace: 'nowrap',
        }}
      >
        {data.label}
      </div>

      {/* Service name */}
      <div style={{ fontSize: '10px', color: 'var(--text-muted)', marginTop: '2px' }}>
        {service.name}
      </div>

      {/* Cost badge (if available from canvas state) */}
      {data.costMonthly != null && (
        <div
          style={{
            marginTop: '6px',
            fontSize: '10px',
            color: 'var(--primary)',
            fontWeight: 600,
          }}
        >
          ${data.costMonthly.toFixed(2)}/mo
        </div>
      )}

      <Handle type="source" position={Position.Bottom} style={{ background: 'var(--text-muted)' }} />
    </div>
  );
};
