import aws_cdk as cdk
from aws_cdk import (
    aws_dynamodb as ddb,
    Stack,
    aws_sqs as sqs,
    aws_events as events,
    aws_events_targets as targets,
    aws_lambda as _lambda,
    aws_apigateway as apigw,
    RemovalPolicy
)
from constructs import Construct

class UserRegisterStack(Stack):

    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        env = self.node.try_get_context("env") or "dev"
        config = self.node.try_get_context(env)

        removal_policy = RemovalPolicy.DESTROY if config.get('destroy-service') == "destroy" else RemovalPolicy.RETAIN

        table_user = ddb.Table(self, "UserTable",
            partition_key=ddb.Attribute(name="user_id", type=ddb.AttributeType.STRING),
            removal_policy=removal_policy
        )

        table_idempotency = ddb.Table(self, 'IdempotencyTable',
            partition_key=ddb.Attribute(name="id", type=ddb.AttributeType.STRING),
            time_to_live_attribute="expiration",
            removal_policy=removal_policy
        )

        error_queue = sqs.Queue(self, "UserQueue",
            retention_period = cdk.Duration.days(4)
        )

        bus_data = events.EventBus(self, "UserEventBus",
            event_bus_name="UserRegisteredBus"
        )

        user_register_lambda = _lambda.Function(self, "UserRegisterFunction",
            runtime=_lambda.Runtime.PYTHON_3_9,
            handler="user_register.handler",
            code=_lambda.Code.from_asset("lambda"),
            log_retention=cdk.aws_logs.RetentionDays.ONE_WEEK,
            environment={
                "TABLE_NAME": table_user.table_name,
                "EVENT_BUS_NAME": bus_data.event_bus_name
            }
        )

        welcome_lambda = _lambda.Function(self, "WelcomeFunction",
            runtime=_lambda.Runtime.PYTHON_3_9,
            handler="welcome.handler",
            code=_lambda.Code.from_asset("lambda"),
            log_retention=cdk.aws_logs.RetentionDays.ONE_WEEK,
            environment={
                "IDEMPOTENCY_TABLE_NAME": table_idempotency.table_name
            }
        )

        table_user.grant_write_data(user_register_lambda)
        bus_data.grant_put_events_to(user_register_lambda)
        table_idempotency.grant_read_write_data(welcome_lambda)

        rule_register = events.Rule(self, "UserRegisteredRule",
            event_bus=bus_data,
            event_pattern=events.EventPattern(
                source=["user.registered"],
                detail_type=["UserRegistered"]
            )
        )

        rule_register.add_target(targets.LambdaFunction(welcome_lambda,
                dead_letter_queue=error_queue,
                max_event_age=cdk.Duration.hours(2),
                retry_attempts=2
            )
        )

        apigw.LambdaRestApi(self, "UserRegisterAPI", handler=user_register_lambda, proxy=False
        ).root.add_resource("users").add_method("POST")