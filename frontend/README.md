# CloudForge Frontend

React + TypeScript frontend for CloudForge — visual AWS infrastructure management.

**Tech stack**: React 18, TypeScript, React Flow, Zustand, Tailwind CSS, Vite

---

## Getting Started

```bash
cd frontend
npm install
npm run dev       # http://localhost:3000
npm run build     # Production build
npm run lint      # ESLint
```

**Environment variables** (create `.env.local`):
```
VITE_API_URL=http://localhost:8000
```

---

## Application Structure

```
src/
├── components/
│   ├── auth/
│   │   ├── LoginPage.tsx          # Split-panel login with AWS branding
│   │   └── ProtectedRoute.tsx     # JWT-guarded routes
│   │
│   ├── admin/
│   │   ├── AdminDashboard.tsx     # Overview: all roles, costs, resources
│   │   ├── RoleManager.tsx        # Role list + create/edit cards
│   │   ├── RoleCreateWizard.tsx   # Multi-step role creation wizard
│   │   │   ├── Step1_BasicInfo    # Name, description, region
│   │   │   ├── Step2_Services     # Service picker with cost preview
│   │   │   ├── Step3_IamPolicy    # Generated policy + setup guide
│   │   │   └── Step4_Credentials  # AWS credentials form
│   │   ├── IamPolicyViewer.tsx    # Policy JSON + Console/CLI tabs
│   │   ├── RunningServices.tsx    # Deployed resources per role
│   │   └── UserRoleAssigner.tsx   # Assign users to roles
│   │
│   ├── canvas/
│   │   ├── VpcCanvas.tsx          # Main React Flow canvas
│   │   ├── ResourceNode.tsx       # AWS service node component
│   │   ├── ResourcePalette.tsx    # Left sidebar — draggable service icons
│   │   ├── ConnectionEdge.tsx     # Custom edge with data-flow animation
│   │   └── SubnetZone.tsx         # AZ lane background component
│   │
│   ├── resources/
│   │   ├── ResourceConfigPanel.tsx # Right panel — selected node config
│   │   ├── EC2Config.tsx
│   │   ├── RDSConfig.tsx
│   │   ├── LambdaConfig.tsx
│   │   ├── S3Config.tsx
│   │   └── ... (per service)
│   │
│   ├── cost/
│   │   ├── CostPanel.tsx          # Bottom bar: total cost USD + INR
│   │   ├── CostBreakdown.tsx      # Per-resource cost table
│   │   ├── CostDiffModal.tsx      # Before/after cost diff before deploy
│   │   └── CurrencyToggle.tsx     # USD ↔ INR toggle
│   │
│   ├── deploy/
│   │   ├── DeployPanel.tsx        # Right panel: HCL preview + deploy actions
│   │   ├── LogStream.tsx          # WebSocket log stream terminal
│   │   └── DeployHistory.tsx      # Past deployments list
│   │
│   └── ui/                        # Stitch design system components
│       ├── Button.tsx
│       ├── Card.tsx
│       ├── Modal.tsx
│       ├── Badge.tsx
│       ├── Select.tsx
│       ├── Input.tsx
│       ├── LogViewer.tsx
│       ├── CostBadge.tsx
│       ├── AWSServiceCard.tsx
│       └── StatusIndicator.tsx
│
├── hooks/
│   ├── useAuth.ts                 # Auth state + login/logout
│   ├── useCanvas.ts               # Canvas save/load debouncing
│   ├── useCostEstimate.ts         # Real-time cost polling
│   └── useDeploySocket.ts         # WebSocket connection management
│
├── store/
│   ├── authStore.ts               # User, token, role
│   ├── canvasStore.ts             # Nodes, edges, viewport
│   └── deployStore.ts             # Deploy status, logs
│
├── api/
│   ├── client.ts                  # Axios instance with auth interceptor
│   ├── auth.ts
│   ├── admin.ts                   # Admin CRUD + IAM policy endpoints
│   ├── canvas.ts
│   ├── cost.ts
│   └── deploy.ts
│
├── config/
│   └── aws-icons.ts               # AWS service icon registry
│
└── types/
    ├── canvas.ts
    ├── role.ts
    └── cost.ts
```

---

## Admin Role Creation Wizard

The wizard guides admins through creating a role in 4 steps:

### Step 1 — Basic Info
Fields: Role name, description, AWS region, AWS account ID.

### Step 2 — Assign Services
A grid of AWS service cards grouped by category (Compute, Storage, Database, Network, Messaging, Security). Each card shows the service icon, name, and typical cost range. Admins check/uncheck services.

As services are selected, the UI calls `POST /api/v1/admin/roles/preview-iam-policy` and shows the total IAM action count live.

### Step 3 — IAM Policy & AWS Setup
Displays the generated IAM policy with two tabs:

**AWS Console tab** — numbered steps:
1. Sign in to AWS Console → IAM
2. Create policy (paste JSON)
3. Create IAM user
4. Generate access keys

**CLI tab** — ready-to-run commands:
```bash
aws iam create-policy --policy-name CloudForge-web-team-Policy ...
aws iam create-user --user-name cloudforge-web-team-terraform
aws iam attach-user-policy ...
aws iam create-access-key ...
```

A "Copy JSON" button copies the policy document. A "Download" button saves it as `cloudforge-{role-name}-policy.json`.

### Step 4 — AWS Credentials
Form fields: Access Key ID, Secret Access Key, optional Role ARN (for assume-role auth).

Validates format client-side (AKIA/ASIA prefix, lengths) before submitting to `PUT /api/v1/admin/roles/{id}/credentials`.

---

## VPC Canvas

### Drag and Drop
1. Services live in the left palette grouped by category
2. Drag a service icon onto the canvas
3. A resource node appears at the drop point
4. Click the node to open its config panel on the right
5. Draw connections by dragging from a node's output handle to another node's input handle

### Resource Node Config
Each resource type has a custom config panel:

| Service | Key Config Fields |
|---------|------------------|
| EC2 | Instance type, count, AMI, key pair, security groups |
| RDS | Engine, instance class, Multi-AZ toggle, storage GB, master credentials |
| Lambda | Runtime, memory, timeout, handler, env vars |
| ECS | Launch type, CPU, memory, image, desired count |
| EKS | K8s version, node instance types, min/max/desired nodes |
| S3 | Bucket name, storage class, versioning, monthly GBs |
| DynamoDB | Billing mode, hash key, read/write capacity |
| ALB | Internal/external, subnets, target port, health check path |

All config changes trigger a cost re-estimate on the bottom bar.

### Canvas Save
Canvas state auto-saves every 30 seconds. Manual save with Ctrl+S. The `is_dirty` flag tracks whether changes have been deployed.

---

## Cost Display

The bottom bar always shows:
```
💰 $142.50/mo  |  ₹11,899/mo  |  Nodes: 8  |  [Plan]  [▶ Run Config]
```

Currency toggles between USD and INR. The INR rate is fetched from `GET /api/v1/cost/exchange-rates`.

Before deploying, a **Cost Diff Modal** appears showing:
```
Before:  $98.20/mo  (₹8,200/mo)
After:   $142.50/mo (₹11,899/mo)
Change:  +$44.30/mo (+₹3,699/mo)  (+45.1%)
```

---

## Design System (Stitch)

See [DESIGN.md](../DESIGN.md) for the complete design specification including:
- Color tokens (AWS orange brand, service category colors)
- Typography scale
- Component specifications (Button, Card, AWSServiceCard, CostBadge, LogViewer)
- Screen wireframes
- Motion & animation guidelines
- Accessibility requirements

---

## Key Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `react` | 18 | UI framework |
| `reactflow` | 11 | Node-based VPC canvas |
| `zustand` | 4 | State management |
| `tailwindcss` | 3 | Utility CSS |
| `axios` | 1 | HTTP client |
| `@tanstack/react-query` | 5 | Server state / caching |
| `react-router-dom` | 6 | Routing |
| `lucide-react` | latest | UI icons |
