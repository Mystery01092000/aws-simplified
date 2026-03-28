import { useCallback, useRef, useState } from 'react';
import { Button } from '../ui/Button';
import { useNavigate } from 'react-router-dom';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  addEdge,
  type Connection,
  type Edge,
  ReactFlowProvider,
  type Node,
  BackgroundVariant
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import { ResourceNode } from '../components/canvas/ResourceNode';
import { ResourcePalette } from '../components/canvas/ResourcePalette';
import { AWS_SERVICES, SERVICE_BY_RESOURCE_TYPE } from '../config/aws-icons';
import { DeployPanel } from '../components/deploy/DeployPanel';

const nodeTypes = {
  resourceNode: ResourceNode,
};

let id = 0;
const getId = () => `dndnode_${id++}`;

const CanvasContent = () => {
  const navigate = useNavigate();
  const reactFlowWrapper = useRef<HTMLDivElement>(null);
  const [nodes, setNodes, onNodesChange] = useNodesState<Node>([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState<Edge>([]);
  const [reactFlowInstance, setReactFlowInstance] = useState<any>(null);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);
  const [showDeployPanel, setShowDeployPanel] = useState(false);

  const onConnect = useCallback(
    (params: Connection | Edge) => setEdges((eds) => addEdge({ ...params, animated: true, style: { stroke: 'var(--primary)', strokeWidth: 2 } } as Edge, eds)),
    [setEdges]
  );

  const onDragOver = useCallback((event: React.DragEvent) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = 'move';
  }, []);

  const onDrop = useCallback(
    (event: React.DragEvent) => {
      event.preventDefault();

      const type = event.dataTransfer.getData('application/reactflow');
      const serviceId = event.dataTransfer.getData('application/serviceId');
      const resourceType = event.dataTransfer.getData('application/resourceType');

      if (typeof type === 'undefined' || !type || !reactFlowInstance) {
        return;
      }

      const position = reactFlowInstance.screenToFlowPosition({
        x: event.clientX,
        y: event.clientY,
      });

      const service =
        (resourceType && SERVICE_BY_RESOURCE_TYPE[resourceType]) ||
        Object.values(AWS_SERVICES).find(s => s.id === serviceId);

      const newNode: Node = {
        id: getId(),
        type,
        position,
        data: {
          label: service?.name ?? serviceId ?? 'Resource',
          serviceId: service?.id ?? serviceId,
          resourceType: service?.resourceType ?? resourceType ?? serviceId?.toUpperCase(),
          config: {},
        },
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [reactFlowInstance, setNodes]
  );
  
  const onNodeClick = useCallback((_: any, node: Node) => {
    setSelectedNode(node);
  }, []);
  
  const onPaneClick = useCallback(() => {
    setSelectedNode(null);
  }, []);

  return (
    <div style={{ height: '100vh', width: '100vw', display: 'flex', flexDirection: 'column' }}>
      
      {/* TopBar */}
      <div style={{ height: '56px', borderBottom: '1px solid var(--border)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 20px', background: 'var(--bg-canvas)' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '24px' }}>
          <h3 style={{ margin: 0, color: 'var(--primary)' }}>≡ CloudForge</h3>
          <select style={{ background: 'transparent', border: 'none', fontWeight: 'bold', color: 'var(--text-main)', outline: 'none' }}>
            <option>my-production-vpc</option>
          </select>
          <select style={{ background: 'transparent', border: 'none', color: 'var(--text-main)', outline: 'none' }}>
            <option>us-east-1</option>
          </select>
        </div>
        <div style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
          <Button variant="ghost" size="sm" onClick={() => navigate('/admin')}>Admin Roles</Button>
          <div style={{ width: '32px', height: '32px', borderRadius: '50%', background: 'var(--bg-surface-elevated)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontWeight: 'bold' }}>
            A
          </div>
        </div>
      </div>
      
      {/* Main Layout */}
      <div style={{ display: 'flex', flex: 1, overflow: 'hidden' }}>
        
        <ResourcePalette />

        {/* Center Canvas Area */}
        <div style={{ flex: 1, background: 'var(--bg-canvas)', position: 'relative' }} ref={reactFlowWrapper}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onInit={setReactFlowInstance}
            onDrop={onDrop}
            onDragOver={onDragOver}
            onNodeClick={onNodeClick}
            onPaneClick={onPaneClick}
            nodeTypes={nodeTypes}
            fitView
            colorMode="dark"
          >
            <Background variant={BackgroundVariant.Dots} gap={20} size={1} color="var(--border)" />
            <Controls />
            <MiniMap
              nodeColor={(n: any) => {
                const byType = n.data.resourceType && SERVICE_BY_RESOURCE_TYPE[n.data.resourceType];
                const byId = Object.values(AWS_SERVICES).find(s => s.id === n.data.serviceId);
                return (byType ?? byId)?.color ?? '#888';
              }}
              style={{ background: 'var(--bg-surface)' }}
            />
          </ReactFlow>
        </div>

        {/* Right Properties Panel */}
        <div style={{ width: '320px', borderLeft: '1px solid var(--border)', background: 'var(--bg-surface)', padding: '20px', overflowY: 'auto' }}>
          <h3 style={{ borderBottom: '1px solid var(--border)', paddingBottom: '12px', marginBottom: '20px' }}>Properties</h3>
          
          {selectedNode ? (
            <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
              <div>
                <label style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Resource Name</label>
                <input 
                  type="text" 
                  value={selectedNode.data.label as string} 
                  onChange={(e) => {
                    setNodes(nds => nds.map(n => n.id === selectedNode.id ? { ...n, data: { ...n.data, label: e.target.value } } : n));
                  }}
                  style={{ width: '100%', marginTop: '4px' }}
                />
              </div>
              
              {selectedNode.data.serviceId === 'ec2' && (
                <>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Instance Type</label>
                    <select style={{ width: '100%', marginTop: '4px' }} defaultValue="t3.medium">
                      <option value="t3.micro">t3.micro</option>
                      <option value="t3.medium">t3.medium</option>
                      <option value="m5.large">m5.large</option>
                    </select>
                  </div>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--text-muted)' }}>AMI</label>
                    <select style={{ width: '100%', marginTop: '4px' }} defaultValue="ami-lnx">
                      <option value="ami-lnx">Amazon Linux 2023</option>
                      <option value="ami-ubt">Ubuntu 22.04 LTS</option>
                    </select>
                  </div>
                  <div>
                    <label style={{ fontSize: '12px', color: 'var(--text-muted)' }}>Count</label>
                    <input type="number" defaultValue={1} min={1} max={100} style={{ width: '100%', marginTop: '4px' }} />
                  </div>
                </>
              )}
            </div>
          ) : (
            <div style={{ color: 'var(--text-muted)', fontSize: '14px', textAlign: 'center', marginTop: '40px' }}>
              Select a node on the canvas to view and edit its properties
            </div>
          )}
        </div>
      </div>

      {/* Bottom Bar */}
      <div style={{ height: '48px', borderTop: '1px solid var(--border)', background: 'var(--bg-surface)', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 20px', zIndex: 10 }}>
        <div style={{ display: 'flex', gap: '24px', alignItems: 'center' }}>
          <span style={{ fontWeight: 'bold' }}>💰 <span style={{ color: 'var(--primary)' }}>$142.50</span> / mo</span>
          <span style={{ color: 'var(--text-muted)', fontSize: '14px' }}>Nodes: {nodes.length}</span>
        </div>
        <div style={{ display: 'flex', gap: '12px' }}>
          <Button variant="secondary" size="sm" onClick={() => setShowDeployPanel(true)}>Plan Changes</Button>
          <Button variant="primary" size="sm" onClick={() => setShowDeployPanel(true)}>▶ Run Config</Button>
        </div>
      </div>
      
      {showDeployPanel && <DeployPanel onClose={() => setShowDeployPanel(false)} />}
    </div>
  );
};

export const Canvas = () => (
  <ReactFlowProvider>
    <CanvasContent />
  </ReactFlowProvider>
);
