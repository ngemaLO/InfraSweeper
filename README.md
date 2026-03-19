# InfraSweeper

InfraSweeper is an AWS Lambda-based automation tool designed to clean up stale and unused AWS resources in test and sandbox environments.

## 🚀 Features
- Deletes stale CloudFormation stacks
- Removes unattached EBS volumes
- Cleans up old snapshots
- Tag-based exclusion support (`do-not-delete`)
- Configurable retention via environment variables

## 🏗 Architecture
- AWS Lambda
- EventBridge (scheduled trigger)
- AWS APIs via boto3

## ⚙️ Deployment

### Manual (Original Approach)
1. Create Lambda (Python 3.11)
2. Upload `lambda_function.py`
3. Add IAM permissions:
   - cloudformation:DescribeStacks
   - cloudformation:DeleteStack
   - ec2:DescribeVolumes
   - ec2:DeleteVolume
   - ec2:DescribeSnapshots
   - ec2:DeleteSnapshot
4. Create EventBridge rule (rate(1 day))

---

### SAM Deployment (Optional)

```bash
sam build
sam deploy --guided
```

## 🔧 Configuration

| Variable | Default | Description |
|---------|--------|------------|
| STACK_RETENTION_DAYS | 1 | Stack age threshold |
| SNAPSHOT_RETENTION_DAYS | 7 | Snapshot age threshold |
| EXCLUDE_TAG | do-not-delete | Resources to skip |

## ⚠️ Warning
This tool deletes resources permanently. Use in non-production.

## 📊 Impact
- Reduced the number of running stacks
- Reduce infrastructure costs + clutter significantly
