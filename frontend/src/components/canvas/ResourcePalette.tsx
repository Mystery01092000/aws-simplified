import React, { useState } from 'react';
import { CATEGORIES, AwsService } from '../../config/aws-icons';

export const ResourcePalette = () => {
  const [search, setSearch] = useState('');

  const onDragStart = (event: React.DragEvent, service: AwsService) => {
    event.dataTransfer.setData('application/reactflow', 'resourceNode');
    event.dataTransfer.setData('application/serviceId', service.id);
    event.dataTransfer.setData('application/resourceType', service.resourceType);
    event.dataTransfer.effectAllowed = 'move';
  };

  const filtered = search.trim().toLowerCase();
  const visibleCategories = CATEGORIES.map(cat => ({
    ...cat,
    services: cat.services.filter(
      s =>
        !filtered ||
        s.name.toLowerCase().includes(filtered) ||
        s.resourceType.toLowerCase().includes(filtered)
    ),
  })).filter(cat => cat.services.length > 0);

  return (
    <div
      style={{
        width: '240px',
        borderRight: '1px solid var(--border)',
        background: 'var(--bg-canvas)',
        display: 'flex',
        flexDirection: 'column',
        overflowY: 'auto',
      }}
    >
      {/* Search */}
      <div style={{ padding: '12px', borderBottom: '1px solid var(--border)' }}>
        <input
          type="text"
          placeholder="Search services…"
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{
            width: '100%',
            padding: '6px 10px',
            background: 'var(--bg-surface)',
            border: '1px solid var(--border)',
            borderRadius: '6px',
            color: 'var(--text-main)',
            fontSize: '13px',
            outline: 'none',
            boxSizing: 'border-box',
          }}
        />
      </div>

      {/* Categories */}
      <div style={{ padding: '12px', flex: 1, overflowY: 'auto' }}>
        {visibleCategories.map(category => (
          <div key={category.name} style={{ marginBottom: '20px' }}>
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                marginBottom: '8px',
              }}
            >
              <div
                style={{
                  width: '8px',
                  height: '8px',
                  borderRadius: '50%',
                  background: category.color,
                }}
              />
              <h4
                style={{
                  color: 'var(--text-muted)',
                  fontSize: '11px',
                  textTransform: 'uppercase',
                  letterSpacing: '1px',
                  margin: 0,
                }}
              >
                {category.name}
              </h4>
            </div>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
              {category.services.map(service => {
                const Icon = service.icon;
                return (
                  <div
                    key={service.id}
                    draggable
                    onDragStart={e => onDragStart(e, service)}
                    title={service.costRange ? `${service.name} — ${service.costRange}` : service.name}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '10px',
                      padding: '7px 8px',
                      cursor: 'grab',
                      background: 'var(--bg-surface)',
                      borderRadius: '6px',
                      border: '1px solid var(--border)',
                      transition: 'border-color 0.15s, background 0.15s',
                      userSelect: 'none',
                    }}
                    onMouseOver={e => {
                      e.currentTarget.style.borderColor = service.color;
                      e.currentTarget.style.background = `${service.color}0d`;
                    }}
                    onMouseOut={e => {
                      e.currentTarget.style.borderColor = 'var(--border)';
                      e.currentTarget.style.background = 'var(--bg-surface)';
                    }}
                    onMouseDown={e => { e.currentTarget.style.cursor = 'grabbing'; }}
                    onMouseUp={e => { e.currentTarget.style.cursor = 'grab'; }}
                  >
                    {/* Icon badge */}
                    <div
                      style={{
                        width: '28px',
                        height: '28px',
                        borderRadius: '5px',
                        background: `${service.color}18`,
                        border: `1px solid ${service.color}35`,
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'center',
                        flexShrink: 0,
                      }}
                    >
                      <Icon size={15} color={service.color} />
                    </div>

                    {/* Name + cost */}
                    <div style={{ overflow: 'hidden' }}>
                      <div
                        style={{
                          fontSize: '13px',
                          fontWeight: 500,
                          whiteSpace: 'nowrap',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                        }}
                      >
                        {service.name}
                      </div>
                      {service.costRange && (
                        <div style={{ fontSize: '10px', color: 'var(--text-muted)', marginTop: '1px' }}>
                          {service.costRange}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        ))}

        {visibleCategories.length === 0 && (
          <div style={{ color: 'var(--text-muted)', fontSize: '13px', textAlign: 'center', paddingTop: '24px' }}>
            No services match "{search}"
          </div>
        )}
      </div>
    </div>
  );
};
