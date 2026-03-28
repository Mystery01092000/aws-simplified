import {
  Server, Database, HardDrive, Globe, Zap, Network,
  Shield, Cpu, Package, Key, Activity, Workflow,
  MessageSquare, Bell, Radio, Users, Search,
  Cloud, Layers, Lock, Code2, Waves,
} from 'lucide-react';

export interface AwsService {
  id: string;
  resourceType: string;  // matches backend SUPPORTED_SERVICES key
  icon: React.ComponentType<{ size?: number; color?: string }>;
  name: string;
  category: string;
  color: string;
  costRange?: string;
}

// ---------------------------------------------------------------------------
// Service catalogue — all 32 supported services
// ---------------------------------------------------------------------------
export const AWS_SERVICES: Record<string, AwsService> = {
  // --- Compute ---
  EC2: {
    id: 'ec2', resourceType: 'EC2', icon: Server,
    name: 'Amazon EC2', category: 'Compute', color: '#FF9900', costRange: '$0.01–$35/hr',
  },
  LAMBDA: {
    id: 'lambda', resourceType: 'LAMBDA', icon: Zap,
    name: 'AWS Lambda', category: 'Compute', color: '#FF9900', costRange: 'Pay per call',
  },
  ECS: {
    id: 'ecs', resourceType: 'ECS', icon: Cpu,
    name: 'Amazon ECS', category: 'Compute', color: '#FF9900', costRange: '$0.04/vCPU·hr',
  },
  EKS: {
    id: 'eks', resourceType: 'EKS', icon: Layers,
    name: 'Amazon EKS', category: 'Compute', color: '#FF9900', costRange: '$0.10/hr + nodes',
  },
  ASG: {
    id: 'asg', resourceType: 'ASG', icon: Server,
    name: 'Auto Scaling Group', category: 'Compute', color: '#FF9900', costRange: 'Free + EC2',
  },

  // --- Storage ---
  S3: {
    id: 's3', resourceType: 'S3', icon: HardDrive,
    name: 'Amazon S3', category: 'Storage', color: '#3F8624', costRange: '$0.023/GB',
  },
  EBS: {
    id: 'ebs', resourceType: 'EBS', icon: HardDrive,
    name: 'Amazon EBS', category: 'Storage', color: '#3F8624', costRange: '$0.08–$0.125/GB',
  },
  ECR: {
    id: 'ecr', resourceType: 'ECR', icon: Package,
    name: 'Amazon ECR', category: 'Storage', color: '#3F8624', costRange: '$0.10/GB',
  },

  // --- Database ---
  RDS: {
    id: 'rds', resourceType: 'RDS', icon: Database,
    name: 'Amazon RDS', category: 'Database', color: '#2E73B8', costRange: '$0.017–$1.92/hr',
  },
  DYNAMODB: {
    id: 'dynamodb', resourceType: 'DYNAMODB', icon: Database,
    name: 'Amazon DynamoDB', category: 'Database', color: '#2E73B8', costRange: 'Pay per use',
  },
  ELASTICACHE: {
    id: 'elasticache', resourceType: 'ELASTICACHE', icon: Zap,
    name: 'Amazon ElastiCache', category: 'Database', color: '#2E73B8', costRange: '$0.017–$0.468/hr',
  },
  OPENSEARCH: {
    id: 'opensearch', resourceType: 'OPENSEARCH', icon: Search,
    name: 'Amazon OpenSearch', category: 'Database', color: '#2E73B8', costRange: '$0.036–$0.50/hr',
  },

  // --- Network ---
  ALB: {
    id: 'alb', resourceType: 'ALB', icon: Network,
    name: 'App Load Balancer', category: 'Network', color: '#8C4FFF', costRange: '$0.008/hr',
  },
  NLB: {
    id: 'nlb', resourceType: 'NLB', icon: Network,
    name: 'Network Load Balancer', category: 'Network', color: '#8C4FFF', costRange: '$0.0225/hr',
  },
  NAT_GATEWAY: {
    id: 'nat_gateway', resourceType: 'NAT_GATEWAY', icon: Globe,
    name: 'NAT Gateway', category: 'Network', color: '#8C4FFF', costRange: '$0.045/hr + data',
  },
  CLOUDFRONT: {
    id: 'cloudfront', resourceType: 'CLOUDFRONT', icon: Cloud,
    name: 'Amazon CloudFront', category: 'Network', color: '#8C4FFF', costRange: '$0.0085/GB',
  },
  ROUTE53: {
    id: 'route53', resourceType: 'ROUTE53', icon: Globe,
    name: 'Amazon Route 53', category: 'Network', color: '#8C4FFF', costRange: '$0.50/zone',
  },
  WAF: {
    id: 'waf', resourceType: 'WAF', icon: Shield,
    name: 'AWS WAF', category: 'Network', color: '#8C4FFF', costRange: '$5/ACL + $0.60/1M req',
  },

  // --- API ---
  API_GATEWAY: {
    id: 'api_gateway', resourceType: 'API_GATEWAY', icon: Code2,
    name: 'API Gateway', category: 'API', color: '#E91E63', costRange: '$1–$3.50/1M calls',
  },

  // --- Messaging & Streaming ---
  SQS: {
    id: 'sqs', resourceType: 'SQS', icon: MessageSquare,
    name: 'Amazon SQS', category: 'Messaging', color: '#FF4F8B', costRange: '$0.40/1M req',
  },
  SNS: {
    id: 'sns', resourceType: 'SNS', icon: Bell,
    name: 'Amazon SNS', category: 'Messaging', color: '#FF4F8B', costRange: '$0.50/1M notifications',
  },
  KINESIS: {
    id: 'kinesis', resourceType: 'KINESIS', icon: Waves,
    name: 'Amazon Kinesis', category: 'Messaging', color: '#FF4F8B', costRange: '$0.015/shard/hr',
  },
  MSK: {
    id: 'msk', resourceType: 'MSK', icon: Radio,
    name: 'Amazon MSK (Kafka)', category: 'Messaging', color: '#FF4F8B', costRange: '$0.046–$3.46/hr',
  },
  EVENTBRIDGE: {
    id: 'eventbridge', resourceType: 'EVENTBRIDGE', icon: Radio,
    name: 'Amazon EventBridge', category: 'Messaging', color: '#FF4F8B', costRange: '$1.00/1M events',
  },

  // --- Auth & Identity ---
  COGNITO: {
    id: 'cognito', resourceType: 'COGNITO', icon: Users,
    name: 'Amazon Cognito', category: 'Security', color: '#DD344C', costRange: '$0.0055/MAU',
  },

  // --- Security ---
  SECURITY_GROUP: {
    id: 'security_group', resourceType: 'SECURITY_GROUP', icon: Shield,
    name: 'Security Group', category: 'Security', color: '#DD344C', costRange: 'Free',
  },
  KMS: {
    id: 'kms', resourceType: 'KMS', icon: Lock,
    name: 'AWS KMS', category: 'Security', color: '#DD344C', costRange: '$1.00/key/mo',
  },
  SECRETS_MANAGER: {
    id: 'secrets_manager', resourceType: 'SECRETS_MANAGER', icon: Key,
    name: 'Secrets Manager', category: 'Security', color: '#DD344C', costRange: '$0.40/secret/mo',
  },
  WAF_rule: {
    // Alias entry — WAF is already in Network, listed here for search completeness
    id: 'waf_sec', resourceType: 'WAF', icon: Shield,
    name: 'AWS WAF (Security)', category: 'Security', color: '#DD344C', costRange: '$5/ACL',
  },

  // --- Developer Tools / Orchestration ---
  STEP_FUNCTIONS: {
    id: 'step_functions', resourceType: 'STEP_FUNCTIONS', icon: Workflow,
    name: 'Step Functions', category: 'Orchestration', color: '#E91E63', costRange: '$0.025/1M transitions',
  },
  CLOUDWATCH: {
    id: 'cloudwatch', resourceType: 'CLOUDWATCH', icon: Activity,
    name: 'Amazon CloudWatch', category: 'Orchestration', color: '#E91E63', costRange: '$0.30/metric/mo',
  },

  // --- Canvas-only (no Terraform resource) ---
  VPC: {
    id: 'vpc', resourceType: 'VPC', icon: Globe,
    name: 'Amazon VPC', category: 'Network', color: '#8C4FFF',
  },
};

// ---------------------------------------------------------------------------
// Category groupings for the palette sidebar
// ---------------------------------------------------------------------------
export const CATEGORIES = [
  {
    name: 'Compute',
    color: '#FF9900',
    services: [
      AWS_SERVICES.EC2, AWS_SERVICES.LAMBDA, AWS_SERVICES.ECS,
      AWS_SERVICES.EKS, AWS_SERVICES.ASG,
    ],
  },
  {
    name: 'Storage',
    color: '#3F8624',
    services: [AWS_SERVICES.S3, AWS_SERVICES.EBS, AWS_SERVICES.ECR],
  },
  {
    name: 'Database',
    color: '#2E73B8',
    services: [
      AWS_SERVICES.RDS, AWS_SERVICES.DYNAMODB,
      AWS_SERVICES.ELASTICACHE, AWS_SERVICES.OPENSEARCH,
    ],
  },
  {
    name: 'Network',
    color: '#8C4FFF',
    services: [
      AWS_SERVICES.ALB, AWS_SERVICES.NLB, AWS_SERVICES.NAT_GATEWAY,
      AWS_SERVICES.CLOUDFRONT, AWS_SERVICES.ROUTE53, AWS_SERVICES.WAF,
    ],
  },
  {
    name: 'API',
    color: '#E91E63',
    services: [AWS_SERVICES.API_GATEWAY],
  },
  {
    name: 'Messaging',
    color: '#FF4F8B',
    services: [
      AWS_SERVICES.SQS, AWS_SERVICES.SNS, AWS_SERVICES.KINESIS,
      AWS_SERVICES.MSK, AWS_SERVICES.EVENTBRIDGE,
    ],
  },
  {
    name: 'Security',
    color: '#DD344C',
    services: [
      AWS_SERVICES.COGNITO, AWS_SERVICES.SECURITY_GROUP,
      AWS_SERVICES.KMS, AWS_SERVICES.SECRETS_MANAGER,
    ],
  },
  {
    name: 'Orchestration',
    color: '#E91E63',
    services: [AWS_SERVICES.STEP_FUNCTIONS, AWS_SERVICES.CLOUDWATCH],
  },
];

// Lookup by resourceType (used in canvas node rendering)
export const SERVICE_BY_RESOURCE_TYPE: Record<string, AwsService> = Object.fromEntries(
  Object.values(AWS_SERVICES).map(s => [s.resourceType, s])
);
