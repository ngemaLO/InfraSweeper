import boto3
import datetime
import os

cf = boto3.client('cloudformation')
ec2 = boto3.client('ec2')

STACK_RETENTION_DAYS = int(os.getenv("STACK_RETENTION_DAYS", "1"))
SNAPSHOT_RETENTION_DAYS = int(os.getenv("SNAPSHOT_RETENTION_DAYS", "7"))
EXCLUDE_TAG = os.getenv("EXCLUDE_TAG", "do-not-delete")

def has_exclusion_tag(tags):
    if not tags:
        return False
    return any(tag['Key'] == EXCLUDE_TAG for tag in tags)

def lambda_handler(event, context):
    deleted_stacks = []
    deleted_volumes = []
    deleted_snapshots = []

    # CloudFormation stacks
    stacks = cf.describe_stacks()['Stacks']
    for stack in stacks:
        if has_exclusion_tag(stack.get("Tags")):
            continue

        if stack['StackStatus'] in ['CREATE_COMPLETE', 'UPDATE_COMPLETE']:
            age = datetime.datetime.now(datetime.timezone.utc) - stack['CreationTime']
            if age.days > STACK_RETENTION_DAYS:
                try:
                    cf.delete_stack(StackName=stack['StackName'])
                    deleted_stacks.append(stack['StackName'])
                except Exception as e:
                    print(e)

    # EBS volumes
    volumes = ec2.describe_volumes()['Volumes']
    for v in volumes:
        if has_exclusion_tag(v.get("Tags")):
            continue

        if v['State'] == 'available':
            try:
                ec2.delete_volume(VolumeId=v['VolumeId'])
                deleted_volumes.append(v['VolumeId'])
            except Exception as e:
                print(e)

    # Snapshots
    snaps = ec2.describe_snapshots(OwnerIds=['self'])['Snapshots']
    for s in snaps:
        if has_exclusion_tag(s.get("Tags")):
            continue

        age = datetime.datetime.now(datetime.timezone.utc) - s['StartTime']
        if age.days > SNAPSHOT_RETENTION_DAYS:
            try:
                ec2.delete_snapshot(SnapshotId=s['SnapshotId'])
                deleted_snapshots.append(s['SnapshotId'])
            except Exception as e:
                print(e)

    return {
        "deleted_stacks": deleted_stacks,
        "deleted_volumes": deleted_volumes,
        "deleted_snapshots": deleted_snapshots
    }
