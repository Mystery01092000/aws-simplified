# CloudForge — Design Document

> GUI-based AWS Resource Management Platform
> Design System: Stitch Design

---

## 1. Design Philosophy

CloudForge follows the **Stitch Design** principles: purposeful connections between elements, like stitches in fabric — each component interlocks intentionally to create a cohesive whole. The UI communicates infrastructure relationships visually, making cloud architecture tangible and accessible.

**Core Principles**:
1. **Spatial Clarity** — Infrastructure has physical metaphors (VPCs as rooms, subnets as zones)
2. **Progressive Disclosure** — Basic view is simple; power users can reveal depth
3. **Immediate Feedback** — Every action has a visible response (cost updates, deploy logs)
4. **Trust through Transparency** — Show the Terraform HCL before running; no black boxes

---

## 2. Color System

### Brand Colors
```
Primary (AWS Orange):   #FF9900    Used for CTAs, active states, brand elements
Primary Dark:           #E68A00    Hover states for primary buttons
Background:             #0D1117    Main canvas background (GitHub dark-inspired)
Surface:                #161B22    Panel backgrounds, cards
Surface Elevated:       #1C2128    Modals, dropdowns
Border:                 #30363D    Card borders, dividers
Border Focus:           #FF9900    Focus rings on interactive elements
```

### Service Category Colors
```
Compute  (EC2, Lambda, ECS):    #FF9900    AWS orange — energy, processing
Storage  (S3, EBS, EFS):        #3F8624    Green — persistence, growth
Database (RDS, DynamoDB):       #2E73B8    Blue — data, reliability
Network  (VPC, ALB, CDN):       #8C4FFF    Purple — connection, flow
Security (IAM, KMS, WAF):       #DD344C    Red — protection, warning
Analytics (Athena, Kinesis):    #00A1C9    Teal — insight, streams
```

### Semantic Colors
```
Success:   #3FB950    Deployment successful, healthy status
Warning:   #D29922    Cost threshold, plan changes
Error:     #F85149    Deploy failed, validation error
Info:      #58A6FF    Informational messages, tips
Muted:     #8B949E    Secondary text, labels, placeholders
```

---

## 3. Typography

```
Display:    Inter 700, 32px, -0.5px tracking    — Page titles
Heading 1:  Inter 600, 24px, -0.3px tracking    — Section headers
Heading 2:  Inter 600, 18px, -0.2px tracking    — Panel headers
Body:       Inter 400, 14px, 0px tracking       — Default text
Body Small: Inter 400, 12px, 0px tracking       — Labels, captions
Code:       JetBrains Mono 400, 13px            — HCL preview, logs
Log:        JetBrains Mono 400, 12px            — Terraform output stream
```

---

## 4. Layout Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│  TOPBAR (56px)                                                   │
│  [CloudForge Logo]  [Project: my-infra ▾]  [Region ▾]  [User] │
├────────┬────────────────────────────────────┬───────────────────┤
│        │                                    │                   │
│  LEFT  │         VPC CANVAS (main)          │   RIGHT PANEL     │
│  PANEL │                                    │   (320px)         │
│  (240px│  ┌─── VPC Boundary ────────────┐  │                   │
│        │  │                             │  │  [Resource Config] │
│  AWS   │  │  [AZ-A]      [AZ-B]        │  │  or               │
│  Service│  │  ┌────┐     ┌────┐        │  │  [Cost Panel]     │
│  Palette│  │  │EC2 │────▶│RDS │        │  │  or               │
│        │  │  └────┘     └────┘        │  │  [Deploy Panel]   │
│  [EC2] │  │       └──[ALB]──┘          │  │                   │
│  [RDS] │  │                             │  │                   │
│  [S3]  │  └─────────────────────────────┘  │                   │
│  [ALB] │                                    │                   │
│  ...   │                                    │                   │
├────────┴────────────────────────────────────┴───────────────────┤
│  BOTTOM BAR (48px)                                              │
│  [💰 Est. $142/mo]  [Nodes: 8]  [Plan]  [Run Config]  [Destroy]│
└─────────────────────────────────────────────────────────────────┘
```

---

## 5. Screen Designs

### 5.1 Login Screen

```
┌─────────────────────────────────────────────────────────────┐
│                                                             │
│   LEFT PANEL (50%)              RIGHT PANEL (50%)           │
│   Dark background               White/surface card          │
│                                                             │
│   ┌───────────────────┐        ┌─────────────────────┐     │
│   │  ☁ CloudForge     │        │                     │     │
│   │                   │        │  Welcome back        │     │
│   │  [Animated AWS    │        │  Sign in to continue │     │
│   │   architecture    │        │                     │     │
│   │   diagram with    │        │  Email               │     │
│   │   flowing lines   │        │  [_________________]│     │
│   │   between icons]  │        │                     │     │
│   │                   │        │  Password            │     │
│   │  "Manage your     │        │  [_________________]│     │
│   │   infrastructure  │        │                     │     │
│   │   visually"       │        │  [  Sign In  ]      │     │
│   │                   │        │                     │     │
│   └───────────────────┘        │  Your role:         │     │
│                                │  ● Admin            │     │
│                                │  ○ Developer        │     │
│                                │  ○ Viewer           │     │
│                                └─────────────────────┘     │
└─────────────────────────────────────────────────────────────┘
```

**Design notes**:
- Left panel: gradient from `#0D1117` to `#1C2128`, subtle AWS service icons floating
- Right panel: clean white space, minimal form
- Role indicator appears after login based on JWT claims

---

### 5.2 Main Canvas — VPC Designer

```
┌────────────────────────────────────────────────────────────────┐
│ ≡ CloudForge    [my-production-vpc ▾]    us-east-1 ▾    👤 Alex│
├────────┬───────────────────────────────────────┬───────────────┤
│PALETTE │                                       │ PROPERTIES    │
│────────│     ┌── VPC: 10.0.0.0/16 ─────────┐  │───────────────│
│COMPUTE │     │                              │  │Amazon EC2     │
│        │     │ ┌─ AZ us-east-1a ──────────┐│  │               │
│⬚ EC2  │     │ │  ┌──────┐   ┌──────┐    ││  │Instance Type  │
│λ Lambda│     │ │  │      │   │      │    ││  │[t3.medium ▾] │
│⊞ ECS  │     │ │  │ EC2  │──▶│ RDS  │    ││  │               │
│        │     │ │  │      │   │      │    ││  │Count          │
│STORAGE │     │ │  └──────┘   └──────┘    ││  │[2         ] │
│        │     │ │      ↑                   ││  │               │
│▣ S3   │     │ └──────┼───────────────────┘│  │AMI            │
│⊟ EBS  │     │        │                    │  │[Amazon Linux ▾│
│        │     │ ┌─ AZ us-east-1b ──────────┐│  │               │
│DATABASE│     │ │  ┌──────┐               ││  │───────────────│
│        │     │ │  │      │               ││  │💰 Cost        │
│⊞ RDS  │     │ │  │ ALB  │               ││  │               │
│◈ Dynamo│     │ │  │      │               ││  │$0.0416/hr     │
│        │     │ │  └──────┘               ││  │$30.34/mo      │
│NETWORK │     │ └──────────────────────────┘│  │$364/yr        │
│        │     └──────────────────────────────┘  │               │
│⊡ VPC  │                                       │               │
│⊡ ALB  │                                       │               │
│        │                                       │               │
├────────┴───────────────────────────────────────┴───────────────┤
│ 💰 $142.50/mo  │  Nodes: 3  │  [Plan Changes]  [▶ Run Config] │
└────────────────────────────────────────────────────────────────┘
```

**Design notes**:
- VPC boundary: dashed border with purple tint (`rgba(140,79,255,0.15)`)
- AZ lanes: subtle horizontal striping with alternating shades
- Resource nodes: 80×80px cards with AWS icon (48px) + service name
- Connections: animated dashed arrows (flow direction indicates data flow)
- Nodes snap to 20px grid
- Canvas supports zoom (0.25x–3x) and pan

---

### 5.3 Resource Node Design

```
┌─────────────────┐          ┌─────────────────┐
│  ┌──────────┐   │          │  ┌──────────┐   │
│  │  [EC2]   │   │          │  │  [EC2]   │   │
│  │   icon   │   │  HOVER → │  │   icon   │   │
│  └──────────┘   │  shadow  │  └──────────┘   │
│  Amazon EC2     │          │  Amazon EC2     │
│  web-server-01  │          │  web-server-01  │
│                 │          │  t3.medium × 2  │
│  ●● ─ connect  │          │  $30.34/mo      │
└─────────────────┘          └─────────────────┘
  Normal state                 Hover/selected state
  80×80px card                 Expanded details
  Dark surface bg              Orange border glow
```

---

### 5.4 Deploy Panel

```
┌──────────────────────────────────────────────────────┐
│  DEPLOYMENT                                          │
│──────────────────────────────────────────────────────│
│  Terraform HCL Preview                      [Copy] │
│  ┌──────────────────────────────────────────────┐   │
│  │ resource "aws_instance" "web-server-01" {    │   │
│  │   ami           = "ami-0c55b159cbfafe1f0"   │   │
│  │   instance_type = "t3.medium"               │   │
│  │   count         = 2                         │   │
│  │   ...                                       │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  ┌──────────────────────────────────────────────┐   │
│  │ [Plan Changes]  [▶ Run Config]  [⚠ Destroy] │   │
│  └──────────────────────────────────────────────┘   │
│                                                      │
│  Deployment Log                          ● RUNNING  │
│  ┌──────────────────────────────────────────────┐   │
│  │ $ terraform apply                           │   │
│  │ Terraform will perform the following:       │   │
│  │ + aws_vpc.main                              │   │
│  │ + aws_subnet.public_1                       │   │
│  │ + aws_instance.web-server-01 (count: 2)     │   │
│  │ ...                                         │   │
│  │ ✓ Apply complete! Resources: 8 added.       │   │
│  └──────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────┘
```

---

### 5.5 Role Manager (Admin Only)

```
┌──────────────────────────────────────────────────────────┐
│  ROLE MANAGEMENT                           [+ New Role]  │
│──────────────────────────────────────────────────────────│
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │  🔴 Admin    │  │  🟡 Developer │  │  🔵 Viewer   │  │
│  │              │  │              │  │              │  │
│  │  Full access │  │  Can create/ │  │  Read-only   │  │
│  │  + IAM mgmt  │  │  edit infra  │  │  view canvas │  │
│  │              │  │              │  │              │  │
│  │  2 users     │  │  5 users     │  │  3 users     │  │
│  │              │  │              │  │              │  │
│  │  [Edit]      │  │  [Edit]      │  │  [Edit]      │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                          │
│  ROLE EDITOR                                             │
│  ┌────────────────────────────────────────────────────┐  │
│  │  Name: [Developer                               ]  │  │
│  │                                                    │  │
│  │  IAM Policies:                                     │  │
│  │  [x] AmazonEC2FullAccess                          │  │
│  │  [x] AmazonRDSFullAccess                          │  │
│  │  [ ] IAMFullAccess                                │  │
│  │  [+ Add Policy]                                   │  │
│  │                                                    │  │
│  │  AWS Account: [123456789012           ]            │  │
│  │  Region:      [us-east-1 ▾           ]            │  │
│  │                                                    │  │
│  │           [Cancel]  [Save Role]                   │  │
│  └────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────┘
```

---

## 6. Component Specifications

### Button

```
Variant     Background   Text        Border       Hover
────────────────────────────────────────────────────────
Primary     #FF9900      #000        none         #E68A00 bg
Secondary   transparent  #FF9900     #FF9900      rgba(255,153,0,0.1) bg
Danger      transparent  #F85149     #F85149      rgba(248,81,73,0.1) bg
Ghost       transparent  #8B949E     none         #1C2128 bg

Size        Height   Padding     Font Size
──────────────────────────────────────────
sm          28px     8px 12px    12px
md          36px     10px 16px   14px
lg          44px     12px 20px   16px
```

### Resource Node Card

```
Default state:
  - Background: #161B22
  - Border: 1px solid #30363D
  - Border-radius: 12px
  - Shadow: 0 4px 16px rgba(0,0,0,0.4)
  - Width: 80px, Height: 80px (collapsed)

Selected state:
  - Border: 2px solid #FF9900
  - Shadow: 0 0 0 4px rgba(255,153,0,0.2), 0 8px 32px rgba(0,0,0,0.5)

Hover state:
  - Border: 1px solid rgba(255,153,0,0.5)
  - Shadow: 0 8px 32px rgba(255,153,0,0.15)
  - Shows expanded details (instance type, count, cost)
```

### Cost Badge

```
< $10/mo:    Green  (#3FB950)   — Low cost
$10–$100/mo: Yellow (#D29922)   — Medium cost
$100+/mo:    Orange (#FF9900)   — High cost
$500+/mo:    Red    (#F85149)   — Expensive
```

---

## 7. Motion & Animation

### Canvas Interactions

```
Node drag:       transform transition 0ms (real-time tracking)
Node drop:       spring animation (stiffness: 300, damping: 30)
Connection draw: cubic-bezier path animates in 200ms
Edge pulse:      data-flow animation, 2s infinite loop
VPC resize:      smooth resize 150ms ease-out
```

### UI Transitions

```
Panel slide:     translateX 250ms cubic-bezier(0.4, 0, 0.2, 1)
Modal:           scale(0.95→1) + opacity 200ms ease-out
Cost update:     number counter animation 500ms
Deploy log line: fade-in 100ms from bottom
Status dot:      pulse animation (success/running/failed)
```

---

## 8. Accessibility

- **WCAG AA** compliance minimum
- All icons have `aria-label` with service name
- Canvas keyboard navigation: Tab to cycle nodes, Arrow keys to move, Enter to select
- Color is never the only differentiator (icons + labels always present)
- Focus rings visible on all interactive elements (2px #FF9900 outline)
- Minimum touch target: 44×44px
- Log viewer: ARIA live region for streaming output
- High contrast mode support via CSS custom properties

---

## 9. Responsive Breakpoints

```
Desktop (≥1280px): Full 3-panel layout (palette + canvas + properties)
Laptop  (≥1024px): Canvas + collapsible panels (toggle via icons)
Tablet  (≥768px):  Canvas only, panels as bottom sheets
Mobile  (<768px):  Not supported (show message to use desktop)
```

---

## 10. UX Flow Diagrams

### Infrastructure Creation Flow

```
Login → Select/Create Project → VPC Canvas Opens
  → Drag services from palette onto canvas
  → Click service to configure (right panel)
  → Draw connections between services
  → Cost estimate updates in real-time (bottom bar)
  → Click "Plan Changes" → See Terraform HCL preview
  → Review changes → Click "Run Config"
  → WebSocket log stream shows progress
  → Success: Canvas shows deployed indicator on nodes
```

### Role Management Flow (Admin only)

```
User Icon (top right) → Admin Panel → Role Manager
  → View existing roles (card grid)
  → Click "+ New Role" → Role editor modal
  → Set name, assign IAM policies, set AWS account
  → Save → Role appears in list
  → Invite users → Assign role
```

---

## 11. Error States

```
Empty Canvas:
  [Centered illustration: cloud outline + dashed border]
  "Drag AWS services here to start building"
  [Browse Services] button → highlights palette

Deploy Failed:
  Bottom bar turns red
  Log stream shows error in red
  Toast: "Deployment failed — see logs below"
  Nodes that failed show red indicator badge

Connection Failed (to AWS):
  Banner: "Cannot connect to AWS — check credentials"
  Affected nodes show warning icon
  [Reconnect] button in banner
```

---

## 12. Admin Role Management UI

### 12.1 Admin Dashboard (`/admin`)

```
┌────────────────────────────────────────────────────────────────┐
│  ADMIN DASHBOARD                             [+ New Role]      │
│────────────────────────────────────────────────────────────────│
│                                                                 │
│  ┌─────────────────┐  ┌─────────────────┐  ┌────────────────┐ │
│  │  Total Roles    │  │  Total Deployed │  │  Monthly Cost  │ │
│  │     4           │  │  Resources: 23  │  │  $842 / ₹70.3K │ │
│  └─────────────────┘  └─────────────────┘  └────────────────┘ │
│                                                                 │
│  ROLES                                                          │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  🔴 admin          Full access    2 users   $0/mo        │   │
│  │  🟡 web-team       EC2·RDS·S3     3 users   $412/mo [▶]  │   │
│  │  🟢 data-eng       S3·DynamoDB    2 users   $230/mo [▶]  │   │
│  │  🔵 ml-team        EC2·EKS·S3     1 user    $200/mo [▶]  │   │
│  └─────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────┘
```

Each role row shows:
- Color-coded indicator (red=admin, yellow=power, green=standard, blue=readonly)
- Role name + allowed service badges
- User count
- Total deployed monthly cost
- Quick-expand `[▶]` to see running resources inline

---

### 12.2 Role Creation Wizard

4-step modal wizard. Progress indicator at top.

```
● Step 1 ─── ○ Step 2 ─── ○ Step 3 ─── ○ Step 4
Basic Info    Services     IAM Policy    Credentials
```

#### Step 1 — Basic Information

```
┌──────────────────────────────────────────────────────────┐
│  CREATE ROLE  •  Step 1 of 4: Basic Info                 │
│──────────────────────────────────────────────────────────│
│                                                          │
│  Role Name *                                             │
│  [web-team                                            ]  │
│  Becomes: cloudforge-web-team-terraform (IAM username)   │
│                                                          │
│  Description                                             │
│  [Web team — EC2, RDS, S3 access                      ]  │
│                                                          │
│  AWS Region *           AWS Account ID                   │
│  [us-east-1 ▾        ]  [123456789012              ]     │
│                                                          │
│  App Permissions                                         │
│  [x] Can deploy infrastructure                           │
│  [x] Can view cost estimates                             │
│  [ ] Can manage roles (admin only)                       │
│                                                          │
│                              [Cancel]  [Next →]          │
└──────────────────────────────────────────────────────────┘
```

#### Step 2 — Assign AWS Services

```
┌──────────────────────────────────────────────────────────┐
│  CREATE ROLE  •  Step 2 of 4: Assign Services            │
│──────────────────────────────────────────────────────────│
│  Select which AWS services this role can create and      │
│  manage. The IAM policy will be auto-generated.          │
│                                                          │
│  COMPUTE                                                 │
│  [x] ⬚ Amazon EC2        [ ] ⊞ Amazon ECS              │
│  [ ] λ AWS Lambda         [ ] ⊞ Amazon EKS              │
│  [ ] ⊡ Auto Scaling                                     │
│                                                          │
│  STORAGE                                                 │
│  [x] ▣ Amazon S3          [ ] ⊟ Amazon EBS              │
│                                                          │
│  DATABASE                                                │
│  [x] ⊞ Amazon RDS         [ ] ◈ DynamoDB                │
│  [ ] ⊞ ElastiCache                                      │
│                                                          │
│  NETWORK                                                 │
│  [x] ⊡ ALB               [ ] ⊡ NLB                     │
│  [ ] ⊡ NAT Gateway        [ ] ⊡ CloudFront              │
│  [ ] ⊡ Route 53                                         │
│                                                          │
│  SECURITY                                                │
│  [x] ⊡ Security Groups    [ ] 🔑 KMS                    │
│                                                          │
│  MESSAGING                                               │
│  [ ] ⊡ SQS               [ ] ⊡ SNS                     │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │ Selected: EC2, S3, RDS, ALB, Security Group        │  │
│  │ IAM actions that will be granted: 73               │  │
│  │ Est. cost range: $0 – depends on usage             │  │
│  └────────────────────────────────────────────────────┘  │
│                                                          │
│                      [← Back]  [Next: View Policy →]     │
└──────────────────────────────────────────────────────────┘
```

Design notes:
- Each service card: 80×60px, AWS icon (32px) + name + checkbox
- Selected cards: orange border + light orange background
- IAM action counter updates live as services are toggled (calls preview endpoint)

#### Step 3 — IAM Policy & AWS Setup Guide

```
┌──────────────────────────────────────────────────────────┐
│  CREATE ROLE  •  Step 3 of 4: Set Up AWS Access          │
│──────────────────────────────────────────────────────────│
│  Follow these steps to create the IAM user in AWS:       │
│                                                          │
│  [AWS Console]  [AWS CLI]   ← tabs                       │
│                                                          │
│  ── AWS Console Steps ──────────────────────────────     │
│                                                          │
│  ● 1  Sign in to AWS Console                             │
│       Open IAM in account 123456789012                   │
│                                                          │
│  ● 2  Create IAM Policy                     [Copy JSON]  │
│       IAM → Policies → Create policy                     │
│       Select JSON tab, paste:                            │
│  ┌──────────────────────────────────────────────────┐    │
│  │ {                                                │    │
│  │   "Version": "2012-10-17",                       │    │
│  │   "Statement": [                                 │    │
│  │     {                                            │    │
│  │       "Sid": "CloudForgeEc2Access",              │    │
│  │       "Effect": "Allow",                         │    │
│  │       ...                                        │    │
│  │     }                                            │    │
│  │   ]                                              │    │
│  │ }                                                │    │
│  └──────────────────────────────────────────────────┘    │
│  Policy name: CloudForge-web-team-Policy                  │
│                                                          │
│  ● 3  Create IAM User                                    │
│       Username: cloudforge-web-team-terraform            │
│       Attach: CloudForge-web-team-Policy                 │
│                                                          │
│  ● 4  Generate Access Keys                               │
│       Security credentials → Create access key          │
│       Use case: Application running outside AWS          │
│       ⚠️ Copy and save — secret key shown once only      │
│                                                          │
│  ● 5  Paste credentials in the next step                 │
│                                            [Download ↓]  │
│                                                          │
│                      [← Back]  [Next: Add Credentials →] │
└──────────────────────────────────────────────────────────┘
```

Design notes:
- Steps are numbered with filled orange circles
- JSON block: monospace, dark background, max-height 180px with scroll
- "Copy JSON" copies to clipboard with toast confirmation
- "Download ↓" saves as `cloudforge-web-team-policy.json`
- CLI tab shows equivalent `aws` commands with syntax highlighting

#### Step 4 — AWS Credentials

```
┌──────────────────────────────────────────────────────────┐
│  CREATE ROLE  •  Step 4 of 4: AWS Credentials            │
│──────────────────────────────────────────────────────────│
│  Enter the access keys from the IAM user you just        │
│  created. These are used by Terraform to deploy.         │
│                                                          │
│  AWS Access Key ID *                                     │
│  [AKIAIOSFODNN7EXAMPLE                                ]  │
│  Must start with AKIA or ASIA (20 characters)            │
│                                                          │
│  AWS Secret Access Key *                                 │
│  [●●●●●●●●●●●●●●●●●●●●  👁             ]               │
│  Minimum 40 characters                                   │
│                                                          │
│  AWS Role ARN  (optional — for assume-role auth)         │
│  [arn:aws:iam::123456789012:role/...              ]      │
│                                                          │
│  ┌────────────────────────────────────────────────────┐  │
│  │ 🔒 Credentials are stored server-side and are      │  │
│  │    never returned in API responses. They are used  │  │
│  │    only by the Terraform runner.                   │  │
│  └────────────────────────────────────────────────────┘  │
│                                                          │
│  Skip for now — credentials can be added later           │
│                                                          │
│             [← Back]  [Create Role]  [Skip & Create]    │
└──────────────────────────────────────────────────────────┘
```

Design notes:
- Secret key field: password input, toggle visibility with eye icon
- Real-time validation: access key format checked as user types
- "Skip & Create" creates the role without credentials (shown as ⚠️ warning in role list)
- "Create Role" is disabled until name + at least 1 service are set

---

### 12.3 Role Detail Panel

Clicking a role opens a side panel with 4 tabs:

```
┌───────────────────────────────────────────────────────────┐
│  web-team                             [Edit]  [Delete]    │
│  Web team — EC2, RDS, S3 access                           │
│  ─────────────────────────────────────────────────────    │
│  [Overview] [IAM Policy] [Credentials] [Running]          │
│  ─────────────────────────────────────────────────────    │
```

**Overview tab**: Allowed services badges, user list, permissions.

**IAM Policy tab**: Same policy JSON + setup guide from Step 3, always accessible. Regenerates if allowed services change.

**Credentials tab**: Shows `✅ Credentials configured` or `⚠️ No credentials — deployments will fail`. Update/remove buttons.

**Running tab**: List of canvases for this role, each showing:
```
  canvas-name          us-east-1   ✅ Deployed   $142/mo
  [EC2] [RDS] [ALB]                ✏️ 3 resources
```

---

### 12.4 Service Allowlist Enforcement

When a user's role has `allowed_services = ["EC2", "S3"]` and they try to drop an `RDS` node on the canvas, the canvas shows:

```
┌────────────────────────────────────────────────────────┐
│  ⛔  Service Not Allowed                               │
│                                                        │
│  Amazon RDS is not in your role's allowed services.    │
│  Contact your admin to add RDS to your role.           │
│                                [Dismiss]               │
└────────────────────────────────────────────────────────┘
```

The node is not added to the canvas. The palette also greys out disallowed services with a lock icon.

---

## Design Assets

- **Icon Pack**: AWS Architecture Icons (official, downloaded from aws.amazon.com/architecture/icons)
- **Font**: Inter (system fallback: -apple-system, BlinkMacSystemFont)
- **Mono Font**: JetBrains Mono (Google Fonts)
- **Canvas Library**: React Flow (reactflow.dev)
- **Icons (UI)**: Lucide React

---

*Design System: Stitch — purposeful, connected, minimal*
*Version: 1.1 | CloudForge + Admin Role Management*
