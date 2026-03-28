# Implementation Plan: AWS Resource Manager (CloudForge)

## Project Overview

**Name**: CloudForge — GUI-based AWS Resource Management Platform
**Vision**: A visual, drag-and-drop AWS infrastructure management tool with role-based access control, cost estimation, and Terraform-powered deployments.

---

## Task Type

- [x] Fullstack (React + FastAPI + Terraform)

---

## Technical Solution

### Synthesized Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    FRONTEND (React/TS)                   │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │  Auth /  │  │  VPC Canvas  │  │  Cost Estimator   │  │
│  │  RBAC UI │  │  (React Flow)│  │  + AWS Logos      │  │
│  └──────────┘  └──────────────┘  └───────────────────┘  │
└──────────────────────────┬──────────────────────────────┘
                           │ REST + WebSocket
┌──────────────────────────▼──────────────────────────────┐
│                  BACKEND (Python/FastAPI)                 │
│  ┌──────────┐  ┌──────────────┐  ┌───────────────────┐  │
│  │  Auth /  │  │  Infra Graph │  │  Terraform        │  │
│  │  JWT/IAM │  │  Manager     │  │  Orchestrator     │  │
│  └──────────┘  └──────────────┘  └─────────┬─────────┘  │
│  ┌──────────┐  ┌──────────────┐            │            │
│  │  AWS     │  │  Cost Calc   │     Celery + Redis      │
│  │  Boto3   │  │  Engine      │            │            │
│  └──────────┘  └──────────────┘            │            │
└──────────────────────────────────┬──────────────────────┘
                                   │
              ┌────────────────────▼──────────────┐
              │         PostgreSQL Database        │
              │  (roles, policies, infra state,    │
              │   resource configs, audit logs)    │
              └────────────────────────────────────┘
                                   │
              ┌────────────────────▼──────────────┐
              │           Terraform CLI            │
              │  (HCL generation → plan → apply)   │
              └────────────────────────────────────┘
                                   │
              ┌────────────────────▼──────────────┐
              │           AWS Cloud                │
              │  (VPC, EC2, RDS, S3, Lambda, etc.) │
              └────────────────────────────────────┘
```

---

## Project Structure

```
aws-simplified/
├── frontend/                          # React + TypeScript
│   ├── public/
│   │   └── aws-icons/                 # AWS service SVG logos
│   ├── src/
│   │   ├── components/
│   │   │   ├── auth/                  # Login, role selection
│   │   │   ├── canvas/                # VPC drag-and-drop canvas
│   │   │   │   ├── VpcCanvas.tsx
│   │   │   │   ├── ResourceNode.tsx
│   │   │   │   ├── ConnectionEdge.tsx
│   │   │   │   └── ResourcePalette.tsx
│   │   │   ├── resources/             # Resource config panels
│   │   │   ├── cost/                  # Cost estimation panel
│   │   │   ├── deploy/                # Terraform deploy panel
│   │   │   └── ui/                    # Stitch design system components
│   │   ├── hooks/
│   │   ├── store/                     # Zustand state management
│   │   ├── api/                       # API client
│   │   └── types/
│   ├── package.json
│   └── tailwind.config.js
│
├── backend/                           # Python FastAPI
│   ├── app/
│   │   ├── main.py                    # FastAPI app entry
│   │   ├── core/
│   │   │   ├── config.py              # Settings (pydantic-settings)
│   │   │   ├── security.py            # JWT + bcrypt
│   │   │   └── database.py            # SQLAlchemy engine
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   ├── auth.py            # Login endpoints
│   │   │   │   ├── roles.py           # Role CRUD
│   │   │   │   ├── policies.py        # IAM policy management
│   │   │   │   ├── resources.py       # Resource management
│   │   │   │   ├── vpc.py             # VPC canvas state
│   │   │   │   ├── deploy.py          # Terraform deploy triggers
│   │   │   │   └── cost.py            # Cost estimation
│   │   ├── models/                    # SQLAlchemy ORM models
│   │   ├── schemas/                   # Pydantic schemas
│   │   ├── services/
│   │   │   ├── aws_service.py         # Boto3 wrapper
│   │   │   ├── terraform_service.py   # HCL generation + CLI runner
│   │   │   ├── cost_service.py        # AWS Pricing API
│   │   │   └── auth_service.py        # Auth logic
│   │   ├── tasks/                     # Celery tasks
│   │   │   └── terraform_tasks.py
│   │   └── workers/
│   │       └── celery_app.py
│   ├── terraform/                     # Generated terraform workspace
│   │   └── workspaces/                # Per-project workspaces
│   ├── alembic/                       # DB migrations
│   ├── tests/
│   ├── requirements.txt
│   └── Dockerfile
│
├── docker-compose.yml
├── DESIGN.md                          # Design document (generated)
└── README.md
```

---

## Implementation Steps

### Phase 0: Project Setup (Day 1)

#### Step 0.1 — Repository & Docker Setup
- Initialize monorepo with `frontend/` and `backend/` directories
- Create `docker-compose.yml` with services: frontend, backend, postgres, redis
- Set up environment variable templates (`.env.example`)

**Deliverable**: Running `docker-compose up` starts all services

#### Step 0.2 — AWS Icons Asset Collection
- Download official [AWS Architecture Icons](https://aws.amazon.com/architecture/icons/) SVG set
- Organize by category: Compute, Storage, Database, Network, Security, Analytics
- Create icon registry: `frontend/src/config/aws-icons.ts`

**Key Services to Include**:
```typescript
// aws-icons.ts
export const AWS_SERVICES = {
  // Compute
  EC2: { icon: '/aws-icons/ec2.svg', name: 'Amazon EC2', category: 'Compute', color: '#FF9900' },
  Lambda: { icon: '/aws-icons/lambda.svg', name: 'AWS Lambda', category: 'Compute', color: '#FF9900' },
  ECS: { icon: '/aws-icons/ecs.svg', name: 'Amazon ECS', category: 'Compute', color: '#FF9900' },
  EKS: { icon: '/aws-icons/eks.svg', name: 'Amazon EKS', category: 'Compute', color: '#FF9900' },
  // Storage
  S3: { icon: '/aws-icons/s3.svg', name: 'Amazon S3', category: 'Storage', color: '#3F8624' },
  EBS: { icon: '/aws-icons/ebs.svg', name: 'Amazon EBS', category: 'Storage', color: '#3F8624' },
  EFS: { icon: '/aws-icons/efs.svg', name: 'Amazon EFS', category: 'Storage', color: '#3F8624' },
  // Database
  RDS: { icon: '/aws-icons/rds.svg', name: 'Amazon RDS', category: 'Database', color: '#2E73B8' },
  DynamoDB: { icon: '/aws-icons/dynamodb.svg', name: 'Amazon DynamoDB', category: 'Database', color: '#2E73B8' },
  ElastiCache: { icon: '/aws-icons/elasticache.svg', name: 'Amazon ElastiCache', category: 'Database', color: '#2E73B8' },
  // Network
  VPC: { icon: '/aws-icons/vpc.svg', name: 'Amazon VPC', category: 'Network', color: '#8C4FFF' },
  ALB: { icon: '/aws-icons/alb.svg', name: 'Application Load Balancer', category: 'Network', color: '#8C4FFF' },
  CloudFront: { icon: '/aws-icons/cloudfront.svg', name: 'Amazon CloudFront', category: 'Network', color: '#8C4FFF' },
  Route53: { icon: '/aws-icons/route53.svg', name: 'Amazon Route 53', category: 'Network', color: '#8C4FFF' },
  // Security
  IAM: { icon: '/aws-icons/iam.svg', name: 'AWS IAM', category: 'Security', color: '#DD344C' },
  KMS: { icon: '/aws-icons/kms.svg', name: 'AWS KMS', category: 'Security', color: '#DD344C' },
  WAF: { icon: '/aws-icons/waf.svg', name: 'AWS WAF', category: 'Security', color: '#DD344C' },
};
```

---

### Phase 1: Authentication & RBAC (Days 2–4)

#### Step 1.1 — Database Models

```python
# models/user.py
class User(Base):
    __tablename__ = "users"
    id: UUID = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    email: str = Column(String, unique=True, index=True)
    hashed_password: str = Column(String)
    is_active: bool = Column(Boolean, default=True)
    role_id: UUID = Column(ForeignKey("roles.id"))
    created_at: datetime = Column(DateTime, default=datetime.utcnow)

# models/role.py
class Role(Base):
    __tablename__ = "roles"
    id: UUID = Column(UUID(as_uuid=True), primary_key=True, default=uuid4)
    name: str = Column(String, unique=True)  # "admin", "developer", "viewer"
    description: str = Column(String)
    iam_policies: list = Column(JSONB)       # AWS IAM policy documents
    permissions: dict = Column(JSONB)        # App-level permissions
    aws_account_id: str = Column(String)     # AWS account to deploy to
    aws_region: str = Column(String, default="us-east-1")
```

#### Step 1.2 — Auth Endpoints (FastAPI)

```python
# api/v1/auth.py
@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest, db: Session = Depends(get_db)):
    user = await auth_service.authenticate(db, credentials.email, credentials.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_jwt_token({"sub": str(user.id), "role": user.role.name})
    return TokenResponse(access_token=token, role=user.role)

@router.get("/me", response_model=UserResponse)
async def get_current_user(current_user = Depends(get_current_user)):
    return current_user
```

#### Step 1.3 — Frontend Auth

```tsx
// components/auth/LoginPage.tsx
// Stitch Design: Split-panel login with AWS-inspired branding
// Left panel: CloudForge branding + animated AWS architecture diagram
// Right panel: Clean login form with role indicator

const LoginPage = () => {
  const { login } = useAuthStore();
  return (
    <div className="flex h-screen">
      <BrandPanel />  {/* AWS-themed animated illustration */}
      <LoginForm onSubmit={login} />
    </div>
  );
};
```

**Deliverable**: Login flow, JWT storage, role-based route guards

---

### Phase 2: Role & Policy Management (Days 5–7)

#### Step 2.1 — Role Management UI

```tsx
// components/roles/RoleManager.tsx
// Admin view: Create roles, assign IAM policies, set permissions
// - Role cards with permission matrix
// - IAM policy builder (JSON editor + visual mode)
// - AWS policy templates (ReadOnly, PowerUser, Custom)
```

#### Step 2.2 — IAM Policy Service

```python
# services/aws_service.py
class AWSService:
    def __init__(self, role: Role):
        self.iam = boto3.client(
            'iam',
            aws_access_key_id=role.aws_access_key,
            aws_secret_access_key=role.aws_secret_key,
            region_name=role.aws_region
        )

    async def list_managed_policies(self) -> list[Policy]:
        """List AWS managed policies for assignment"""

    async def validate_policy_document(self, policy_doc: dict) -> ValidationResult:
        """Validate IAM policy JSON before saving"""

    async def get_account_info(self) -> AccountInfo:
        """Get AWS account details for the role"""
```

**Deliverable**: Full CRUD for roles, IAM policy assignment, policy validation

---

### Phase 3: VPC Canvas — Drag & Drop (Days 8–13)

#### Step 3.1 — Canvas State Model

```python
# models/vpc_canvas.py
class VpcCanvas(Base):
    __tablename__ = "vpc_canvases"
    id: UUID = primary_key
    name: str
    role_id: UUID = ForeignKey("roles.id")
    project_name: str
    aws_region: str
    canvas_state: dict = Column(JSONB)   # React Flow nodes/edges
    terraform_state: str = Column(Text)  # Last generated HCL
    deployed_at: datetime
    is_dirty: bool = Column(Boolean, default=False)

class ResourceNode(Base):
    __tablename__ = "resource_nodes"
    id: UUID = primary_key
    canvas_id: UUID = ForeignKey("vpc_canvases.id")
    resource_type: str    # "EC2", "RDS", "Lambda", ...
    resource_name: str    # User-defined name
    position: dict        # {x, y} coordinates
    config: dict          # Resource-specific config (instance type, etc.)
    estimated_cost: float # Monthly cost estimate
    connections: list     # IDs of connected resources
```

#### Step 3.2 — React Flow VPC Canvas

```tsx
// components/canvas/VpcCanvas.tsx
import ReactFlow, {
  Background, Controls, MiniMap,
  addEdge, useNodesState, useEdgesState
} from 'reactflow';

const VpcCanvas = () => {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  // Custom node types for each AWS service
  const nodeTypes = {
    ec2: EC2Node,
    rds: RDSNode,
    lambda: LambdaNode,
    s3: S3Node,
    alb: ALBNode,
    subnet: SubnetNode,     // Container node for grouping
    securityGroup: SGNode,  // Container node for SG
  };

  // Drag from palette onto canvas
  const onDrop = useCallback((event: DragEvent) => {
    const serviceType = event.dataTransfer.getData('service-type');
    const position = reactFlowInstance.screenToFlowPosition({ x: event.clientX, y: event.clientY });
    addResourceNode(serviceType, position);
  }, []);

  return (
    <div className="flex h-full">
      <ResourcePalette />  {/* Left sidebar: AWS service icons */}
      <ReactFlow
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        onDrop={onDrop}
        onDragOver={onDragOver}
        snapToGrid
        fitView
      >
        <Background variant="dots" gap={20} />
        <Controls />
        <MiniMap />
        <VpcBoundary />    {/* Visual VPC border */}
        <SubnetZones />    {/* AZ lanes */}
      </ReactFlow>
    </div>
  );
};
```

#### Step 3.3 — Resource Configuration Panel

```tsx
// components/resources/ResourceConfigPanel.tsx
// Right-side panel, opens when resource node is selected
// Dynamically renders config fields based on resource type

const EC2Config = ({ node }: { node: ResourceNode }) => (
  <div className="config-panel">
    <h3><AWSIcon service="EC2" /> Amazon EC2 Configuration</h3>
    <Select label="Instance Type" options={EC2_INSTANCE_TYPES} />
    <Select label="AMI" options={COMMON_AMIS} />
    <NumberInput label="Count" min={1} max={100} />
    <Select label="Key Pair" />
    <MultiSelect label="Security Groups" />
    <CostEstimate monthly={calculateEC2Cost(node.config)} />
  </div>
);
```

#### Step 3.4 — Resource Palette

```tsx
// components/canvas/ResourcePalette.tsx
// Left sidebar organized by AWS service categories
// Each service shows: icon + name + drag handle + hover cost tooltip

const ResourcePalette = () => (
  <div className="palette">
    {CATEGORIES.map(category => (
      <PaletteSection key={category.name} title={category.name} color={category.color}>
        {category.services.map(service => (
          <DraggableServiceItem
            key={service.key}
            service={service}
            draggable
            onDragStart={(e) => e.dataTransfer.setData('service-type', service.key)}
          >
            <img src={service.icon} alt={service.name} className="w-8 h-8" />
            <span>{service.name}</span>
          </DraggableServiceItem>
        ))}
      </PaletteSection>
    ))}
  </div>
);
```

**Deliverable**: Full drag-and-drop VPC canvas with AWS icons, resource config panels, connection drawing

---

### Phase 4: Cost Estimation Engine (Days 14–16)

#### Step 4.1 — Cost Service (Backend)

```python
# services/cost_service.py
class CostService:
    """
    Uses AWS Pricing API (us-east-1) to fetch on-demand prices.
    Falls back to cached pricing data for offline use.
    """

    async def estimate_ec2_cost(self, instance_type: str, count: int, region: str) -> CostEstimate:
        price_per_hour = await self._fetch_ec2_price(instance_type, region)
        return CostEstimate(
            hourly=price_per_hour * count,
            monthly=price_per_hour * count * 730,  # 730 hrs/month
            yearly=price_per_hour * count * 8760
        )

    async def estimate_rds_cost(self, instance_class: str, engine: str, multi_az: bool, region: str) -> CostEstimate:
        ...

    async def estimate_canvas_total(self, canvas_state: dict, region: str) -> TotalCostEstimate:
        """Calculate total monthly cost for all resources in canvas"""
        costs = []
        for node in canvas_state["nodes"]:
            cost = await self._estimate_node_cost(node)
            costs.append(cost)
        return TotalCostEstimate(
            resources=costs,
            total_monthly=sum(c.monthly for c in costs),
            total_yearly=sum(c.yearly for c in costs),
            currency="USD"
        )
```

#### Step 4.2 — Cost Display in UI

```tsx
// components/cost/CostPanel.tsx
// Bottom panel or right sidebar showing live cost estimates

const CostPanel = ({ canvasState }) => {
  const { totalCost, breakdown } = useCostEstimate(canvasState);

  return (
    <div className="cost-panel">
      <div className="total-cost">
        <span className="label">Estimated Monthly Cost</span>
        <span className="amount">${totalCost.monthly.toFixed(2)}/mo</span>
        <span className="yearly">${totalCost.yearly.toFixed(0)}/yr</span>
      </div>
      <CostBreakdownTable items={breakdown} />
      <CostComparisonChart data={breakdown} />
    </div>
  );
};
```

**Deliverable**: Real-time cost estimation per resource and totals, with breakdown chart

---

### Phase 5: Terraform Generation & Deployment (Days 17–21)

#### Step 5.1 — Terraform HCL Generator

```python
# services/terraform_service.py
from jinja2 import Environment, FileSystemLoader

class TerraformService:

    def generate_hcl(self, canvas_state: dict, role: Role) -> str:
        """Convert canvas node/edge state to Terraform HCL"""
        resources = []

        for node in canvas_state["nodes"]:
            generator = self._get_generator(node["resource_type"])
            hcl_block = generator.generate(node["config"], node["resource_name"])
            resources.append(hcl_block)

        # Generate VPC, subnets, route tables from canvas topology
        network_hcl = self._generate_network(canvas_state)

        # Generate security group rules from edges
        sg_hcl = self._generate_security_groups(canvas_state)

        return self._assemble_main_tf(role, network_hcl, sg_hcl, resources)

    def _generate_network(self, canvas_state: dict) -> str:
        """Generate VPC + subnet resources from canvas layout"""
        # Uses Jinja2 template
        return render_template("vpc.tf.j2", vpc=canvas_state["vpc_config"])
```

**Terraform Template Example**:
```hcl
# templates/ec2.tf.j2
resource "aws_instance" "{{ resource_name }}" {
  ami           = "{{ config.ami }}"
  instance_type = "{{ config.instance_type }}"
  count         = {{ config.count }}

  subnet_id              = aws_subnet.{{ config.subnet_ref }}.id
  vpc_security_group_ids = [{% for sg in config.security_groups %}aws_security_group.{{ sg }}.id,{% endfor %}]

  key_name = "{{ config.key_pair }}"

  tags = {
    Name        = "{{ resource_name }}"
    ManagedBy   = "CloudForge"
    Environment = "{{ config.environment }}"
  }
}
```

#### Step 5.2 — Terraform Execution Pipeline

```python
# tasks/terraform_tasks.py
from celery import Celery
import subprocess
import asyncio

@celery_app.task(bind=True)
def run_terraform_deploy(self, canvas_id: str, role_id: str, action: str):
    """
    action: "plan" | "apply" | "destroy"
    Streams output back via WebSocket to frontend.
    """
    workspace_dir = f"/terraform/workspaces/{canvas_id}"

    # Write generated HCL to workspace
    hcl_content = terraform_service.generate_hcl(canvas_state, role)
    write_workspace_files(workspace_dir, hcl_content, role.aws_credentials)

    # Run terraform
    process = subprocess.Popen(
        ["terraform", action, "-auto-approve", "-no-color"],
        cwd=workspace_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    for line in process.stdout:
        # Stream each line to WebSocket clients subscribed to this deployment
        redis_client.publish(f"deploy:{canvas_id}", json.dumps({
            "type": "log",
            "line": line.strip(),
            "timestamp": datetime.utcnow().isoformat()
        }))

    return_code = process.wait()
    status = "success" if return_code == 0 else "failed"
    redis_client.publish(f"deploy:{canvas_id}", json.dumps({"type": "status", "status": status}))
```

#### Step 5.3 — WebSocket for Live Logs

```python
# api/v1/deploy.py
@router.websocket("/ws/deploy/{canvas_id}")
async def deploy_websocket(websocket: WebSocket, canvas_id: str):
    await websocket.accept()
    pubsub = redis_client.pubsub()
    pubsub.subscribe(f"deploy:{canvas_id}")

    for message in pubsub.listen():
        if message["type"] == "message":
            await websocket.send_text(message["data"])

@router.post("/deploy/{canvas_id}")
async def trigger_deploy(canvas_id: str, action: DeployAction, ...):
    """Triggers background Terraform task, returns job ID"""
    task = run_terraform_deploy.delay(canvas_id, role.id, action.type)
    return {"job_id": task.id, "status": "queued"}
```

#### Step 5.4 — Deploy Panel in UI

```tsx
// components/deploy/DeployPanel.tsx
const DeployPanel = ({ canvasId }) => {
  const [logs, setLogs] = useState<string[]>([]);
  const [status, setStatus] = useState<'idle' | 'running' | 'success' | 'failed'>('idle');

  const connectWS = () => {
    const ws = new WebSocket(`ws://api/ws/deploy/${canvasId}`);
    ws.onmessage = (e) => {
      const msg = JSON.parse(e.data);
      if (msg.type === 'log') setLogs(prev => [...prev, msg.line]);
      if (msg.type === 'status') setStatus(msg.status);
    };
  };

  return (
    <div className="deploy-panel">
      <div className="deploy-actions">
        <Button onClick={() => triggerDeploy('plan')} variant="outline">Plan Changes</Button>
        <Button onClick={() => { connectWS(); triggerDeploy('apply'); }} variant="primary">
          Run Config
        </Button>
        <Button onClick={() => triggerDeploy('destroy')} variant="danger">Destroy</Button>
      </div>
      <TerraformPreview canvasId={canvasId} />  {/* Generated HCL preview */}
      <LogStream logs={logs} status={status} />  {/* Live terraform output */}
    </div>
  );
};
```

**Deliverable**: HCL generation from canvas, live deployment with WebSocket log streaming

---

### Phase 6: Stitch Design System (Days 22–24)

#### Design Tokens

```typescript
// ui/design-tokens.ts
export const tokens = {
  colors: {
    // AWS Orange brand
    primary: '#FF9900',
    primaryDark: '#E68A00',
    // Dark canvas background
    canvas: '#0D1117',
    canvasSurface: '#161B22',
    canvasBorder: '#30363D',
    // Status colors
    success: '#3FB950',
    warning: '#D29922',
    danger: '#F85149',
    // Service category colors (matches AWS docs)
    compute: '#FF9900',
    storage: '#3F8624',
    database: '#2E73B8',
    network: '#8C4FFF',
    security: '#DD344C',
  },
  typography: {
    fontFamily: "'Inter', 'SF Pro', system-ui, sans-serif",
    fontMono: "'JetBrains Mono', 'Fira Code', monospace",
  },
  shadows: {
    node: '0 4px 16px rgba(0,0,0,0.4)',
    nodeHover: '0 8px 32px rgba(255,153,0,0.3)',
    panel: '0 0 0 1px rgba(255,255,255,0.05)',
  },
  borderRadius: {
    sm: '4px', md: '8px', lg: '12px', xl: '16px',
  }
};
```

#### Component Library (Stitch Design System)

Key components to build:
- `Button` — primary/secondary/danger/ghost variants
- `Card` — surface container with border
- `Badge` — service category color-coded tags
- `Select`, `Input`, `NumberInput` — form controls
- `Modal` — overlay dialogs
- `Sidebar` — collapsible panel
- `LogViewer` — monospaced streaming terminal
- `CostBadge` — green/yellow/red cost indicator
- `AWSServiceCard` — icon + name + cost in palette
- `DeployButton` — animated run config button
- `StatusIndicator` — deployment status dot

---

### Phase 7: Testing (Days 25–27)

#### Backend Tests (pytest)
```python
# tests/test_terraform_service.py
def test_generate_ec2_hcl():
    canvas = create_test_canvas_with_ec2()
    hcl = terraform_service.generate_hcl(canvas, mock_role)
    assert 'aws_instance' in hcl
    assert 'instance_type' in hcl

# tests/test_cost_service.py
async def test_estimate_ec2_cost():
    estimate = await cost_service.estimate_ec2_cost("t3.micro", 1, "us-east-1")
    assert estimate.monthly > 0
    assert estimate.monthly < 20  # t3.micro is cheap

# tests/test_auth.py
def test_login_invalid_credentials(client):
    response = client.post("/auth/login", json={"email": "x@x.com", "password": "wrong"})
    assert response.status_code == 401
```

#### Frontend Tests (Vitest + Testing Library)
```typescript
// canvas/__tests__/VpcCanvas.test.tsx
test('drops EC2 node onto canvas', async () => {
  render(<VpcCanvas />);
  const palette = screen.getByTestId('resource-palette');
  const canvas = screen.getByTestId('vpc-canvas');
  const ec2Item = within(palette).getByText('Amazon EC2');

  await dragAndDrop(ec2Item, canvas, { x: 300, y: 200 });

  expect(screen.getByTestId('node-ec2')).toBeInTheDocument();
});
```

---

### Phase 8: Docker & Local Dev Setup (Day 28)

```yaml
# docker-compose.yml
version: '3.9'
services:
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    environment:
      - VITE_API_URL=http://localhost:8000
    volumes: ["./frontend:/app", "/app/node_modules"]

  backend:
    build: ./backend
    ports: ["8000:8000"]
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/cloudforge
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=${SECRET_KEY}
    volumes:
      - ./backend:/app
      - terraform_workspaces:/app/terraform/workspaces
    depends_on: [db, redis]
    command: uvicorn app.main:app --reload --host 0.0.0.0

  celery:
    build: ./backend
    command: celery -A app.workers.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql://postgres:postgres@db:5432/cloudforge
      - REDIS_URL=redis://redis:6379
    depends_on: [backend, redis]

  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: cloudforge
      POSTGRES_PASSWORD: postgres
    volumes: [postgres_data:/var/lib/postgresql/data]
    ports: ["5432:5432"]

  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]

volumes:
  postgres_data:
  terraform_workspaces:
```

---

## Key Files Summary

| File | Operation | Description |
|------|-----------|-------------|
| `backend/app/main.py` | Create | FastAPI app entry, CORS, routers |
| `backend/app/services/terraform_service.py` | Create | HCL generator + terraform CLI runner |
| `backend/app/services/cost_service.py` | Create | AWS Pricing API integration |
| `backend/app/tasks/terraform_tasks.py` | Create | Celery background deploy tasks |
| `frontend/src/components/canvas/VpcCanvas.tsx` | Create | Main drag-drop VPC canvas (React Flow) |
| `frontend/src/components/canvas/ResourcePalette.tsx` | Create | AWS service icon palette |
| `frontend/src/config/aws-icons.ts` | Create | AWS service icon registry |
| `frontend/src/components/cost/CostPanel.tsx` | Create | Real-time cost estimation display |
| `frontend/src/components/deploy/DeployPanel.tsx` | Create | Terraform deploy trigger + log stream |
| `frontend/src/ui/design-tokens.ts` | Create | Stitch design tokens |
| `docker-compose.yml` | Create | Full dev environment |
| `DESIGN.md` | Create | Design document (design-md skill) |

---

## Risks and Mitigation

| Risk | Mitigation |
|------|------------|
| AWS credentials security | Store encrypted in DB, never in logs, use per-role IAM roles with minimal permissions |
| Terraform apply failures | Always run `plan` first, show diff, require confirmation; rollback on partial failure |
| Cost estimate accuracy | Cache pricing data, add "estimate only" disclaimer, refresh hourly from AWS Pricing API |
| Canvas state sync | Autosave canvas state every 30s + manual save; optimistic UI with conflict detection |
| Terraform execution time | WebSocket streaming + Celery background task + progress indicator |
| Multi-user concurrency | Lock canvas during active deployment, show "locked by X" banner |

---

## Technology Stack Summary

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| Frontend Framework | React 18 + TypeScript | Best ecosystem for complex UIs |
| UI State | Zustand | Lightweight, perfect for canvas state |
| Canvas | React Flow | Best-in-class for node-based UIs |
| Styling | Tailwind CSS + CSS Modules | Rapid design system implementation |
| Backend Framework | **FastAPI** | Best Python framework: async, fast, great DX, OpenAPI built-in |
| ORM | SQLAlchemy 2.0 + Alembic | Battle-tested async ORM |
| Database | PostgreSQL | JSON columns for flexible canvas state |
| Task Queue | Celery + Redis | Industry standard for long-running tasks |
| AWS SDK | Boto3 | Official AWS Python SDK |
| HCL Generation | Python + Jinja2 templates | Clean, testable template approach |
| Terraform | Terraform CLI (subprocess) | Direct CLI invocation for simplicity |
| Authentication | JWT (python-jose) + bcrypt | Stateless, scalable auth |
| Containerization | Docker + docker-compose | Consistent dev environment |

---

## Implementation Timeline

| Phase | Days | Deliverable |
|-------|------|-------------|
| 0: Setup | 1 | Docker, project structure, AWS icons |
| 1: Auth & RBAC | 2–4 | Login, roles, JWT, role-based routing |
| 2: Role/Policy Mgmt | 5–7 | Role CRUD, IAM policy builder |
| 3: VPC Canvas | 8–13 | Drag-drop canvas, resource nodes, connections |
| 4: Cost Estimation | 14–16 | Per-resource and total cost estimates |
| 5: Terraform Deploy | 17–21 | HCL generation, deploy pipeline, WebSocket logs |
| 6: Design System | 22–24 | Stitch component library, polish |
| 7: Testing | 25–27 | 80%+ coverage, unit + integration + E2E |
| 8: Docker/Docs | 28 | docker-compose, README, DESIGN.md |

**Total: ~4 weeks for MVP**

---

## Phase 9: Admin Role Management & IAM Policy Generator (IMPLEMENTED)

### New Features Added

#### 9.1 — `allowed_services` on Role Model
```python
# New field on Role
allowed_services: list[str]  # e.g. ["EC2", "RDS", "S3"]
# Empty list = no restrictions (admin role)
# Canvas creation validates against this allowlist → 403 if violated
```

#### 9.2 — IAM Policy Generator Service (`services/iam_policy_service.py`)
Maps every supported AWS service to its required IAM actions (least-privilege).
- 19 service types covered (EC2, RDS, Lambda, ECS, EKS, ASG, S3, EBS, DynamoDB, ElastiCache, ALB, NLB, NAT Gateway, CloudFront, Route53, SQS, SNS, KMS, Security Group)
- Always includes VPC + Security Group + Terraform state actions as base
- Generates valid IAM Policy JSON (Version 2012-10-17, grouped by service prefix)
- Generates step-by-step setup guide (AWS Console + CLI)

#### 9.3 — New API Endpoints

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/admin/services` | GET | any | List all supported AWS service types |
| `/admin/roles` | GET/POST | admin | Full role list (incl. inactive) + rich create |
| `/admin/roles/{id}` | PATCH/DELETE | admin | Update/soft-delete role |
| `/admin/roles/{id}/allowed-services` | GET/PUT | admin | Get/replace allowed services list |
| `/admin/roles/{id}/iam-policy` | GET | admin | Generate IAM policy JSON + setup guide |
| `/admin/roles/preview-iam-policy` | POST | admin | Preview policy for service list (no save) |
| `/admin/roles/{id}/credentials` | PUT/DELETE | admin | Save/remove AWS credentials for Terraform |
| `/admin/roles/{id}/running-services` | GET | admin | All canvases + deployed resources under role |
| `/admin/roles/{id}/users` | GET | admin | Users assigned to this role |
| `/admin/users/{id}/role` | PATCH | admin | Assign/unassign role to user |
| `/admin/overview` | GET | admin | Dashboard: all roles + resource + cost summary |

#### 9.4 — Schemas Added (`schemas/role.py`)
- `RoleCredentialsUpdate` — validates AWS access key format (AKIA/ASIA prefix, 20 chars)
- `RoleResponse.from_orm_safe()` — never exposes credentials; returns `has_credentials: bool`
- `SUPPORTED_SERVICES` constant used for validation in create/update

#### 9.5 — Service Allowlist Enforcement (`api/v1/canvas.py`)
Canvas create/update validates that all `resourceType` nodes are in `role.allowed_services`.
Returns `403 Forbidden` with a clear message if violated.

#### 9.6 — Role Setup Flow (Frontend Guide)
1. Admin logs in → navigates to Role Manager
2. Clicks "Create Role" → enters name, description, region
3. Selects allowed services from the supported services list
4. POST `/admin/roles` creates the role
5. Admin opens the role → clicks "Generate IAM Policy"
6. GET `/admin/roles/{id}/iam-policy` returns:
   - Copy-paste ready IAM policy JSON
   - Step-by-step guide (Console tab + CLI tab)
7. Admin clicks "Add Credentials" → enters access key + secret key
8. PUT `/admin/roles/{id}/credentials` saves them
9. Role is now ready → users assigned to it can deploy infrastructure

---

## Updated Timeline

| Phase | Days | Deliverable |
|-------|------|-------------|
| 0: Setup | 1 | Docker, project structure, AWS icons |
| 1: Auth & RBAC | 2–4 | Login, roles, JWT, role-based routing |
| 2: Role/Policy Mgmt | 5–7 | Role CRUD, IAM policy builder |
| 3: VPC Canvas | 8–13 | Drag-drop canvas, resource nodes, connections |
| 4: Cost Estimation | 14–16 | Per-resource and total cost estimates (USD + INR) |
| 5: Terraform Deploy | 17–21 | HCL generation (19 services), deploy pipeline, WebSocket logs |
| 6: Design System | 22–24 | Stitch component library, polish |
| 7: Testing | 25–27 | 80%+ coverage, unit + integration + E2E |
| 8: Docker/Docs | 28 | docker-compose, README, DESIGN.md |
| 9: Admin RBAC | DONE | IAM policy generator, running-services, credentials mgmt |

**Total: ~4 weeks for MVP + Admin RBAC (complete)**

---

## SESSION_ID (for /ccg:execute use)
- CODEX_SESSION: N/A (CCG not available — Claude primary analysis)
- GEMINI_SESSION: N/A (CCG not available — Claude primary analysis)
