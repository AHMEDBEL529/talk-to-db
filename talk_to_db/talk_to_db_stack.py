import os

from aws_cdk import (
    CfnOutput,
    RemovalPolicy,
    SecretValue,
    Stack,
)
import aws_cdk.aws_ec2 as ec2
import aws_cdk.aws_rds as rds
from constructs import Construct


class TalkToDbStack(Stack):
    """Provisions a VPC, security group, and MySQL RDS instance for natural-language SQL demos."""

    def __init__(self, scope: Construct, id: str, **kwargs) -> None:
        super().__init__(scope, id, **kwargs)

        db_user = os.getenv("DB_USER", "admin")
        db_password = os.getenv("DB_PASSWORD", "changeme-in-production")

        vpc = ec2.Vpc(self, "TalkToDbVpc", max_azs=2)

        security_group = ec2.SecurityGroup(
            self,
            "TalkToDbSecurityGroup",
            vpc=vpc,
            allow_all_outbound=True,
        )

        # Demo-only rule: restrict peer CIDR to your own IP in production
        security_group.add_ingress_rule(
            peer=ec2.Peer.any_ipv4(),
            connection=ec2.Port.tcp(3306),
            description="Allow MySQL traffic on port 3306 (restrict CIDR in production)",
        )

        db_instance = rds.DatabaseInstance(
            self,
            "TalkToDbDatabase",
            engine=rds.DatabaseInstanceEngine.mysql(
                version=rds.MysqlEngineVersion.VER_8_0_32
            ),
            vpc=vpc,
            vpc_subnets=ec2.SubnetSelection(subnet_type=ec2.SubnetType.PUBLIC),
            credentials=rds.Credentials.from_password(
                username=db_user,
                password=SecretValue.unsafe_plain_text(db_password),
            ),
            instance_type=ec2.InstanceType.of(
                ec2.InstanceClass.BURSTABLE3,
                ec2.InstanceSize.MICRO,
            ),
            port=3306,
            allocated_storage=80,
            multi_az=False,
            removal_policy=RemovalPolicy.DESTROY,
            deletion_protection=False,
            publicly_accessible=True,
            security_groups=[security_group],
        )

        CfnOutput(
            self,
            "DBInstanceEndpoint",
            value=db_instance.db_instance_endpoint_address,
            description="The endpoint address of the RDS instance",
        )
        CfnOutput(
            self,
            "DBInstancePort",
            value=str(db_instance.db_instance_endpoint_port),
            description="The port number of the RDS instance",
        )
        CfnOutput(
            self,
            "DBInstanceUsername",
            value=db_user,
            description="The username for the RDS instance",
        )
