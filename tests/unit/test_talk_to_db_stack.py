import aws_cdk as core
import aws_cdk.assertions as assertions

from talk_to_db.talk_to_db_stack import TalkToDbStack


def test_rds_instance_and_security_group_created():
    app = core.App()
    stack = TalkToDbStack(app, "talk-to-db")
    template = assertions.Template.from_stack(stack)

    template.has_resource_properties(
        "AWS::RDS::DBInstance",
        {
            "Engine": "mysql",
            "Port": "3306",
            "PubliclyAccessible": True,
        },
    )
    template.resource_count_is("AWS::EC2::SecurityGroup", 1)
