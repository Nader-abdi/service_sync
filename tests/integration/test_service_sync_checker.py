from unittest.mock import MagicMock

import pydantic_core
import pytest
import decimal

from components.enums import ServiceSyncType
from components.models.kafka import KafkaTopics
from components.service_sync_checker.services_data_sync_checker import main
from components.repositories.user_level_system import UserLevelRepository


@pytest.mark.parametrize('users_spent, percent', [
    [0, decimal.Decimal(0)],
    [1, decimal.Decimal(0)],
    [10, decimal.Decimal(2)],
    [15, decimal.Decimal(2)],
    [100, decimal.Decimal(5)],
    [102, decimal.Decimal(5)],
    [1000, decimal.Decimal(15)],
    [10000, decimal.Decimal(15)],
])
def test_get_user_level_discount(panel_user_levels_discount_data, connection, users_spent, percent):
    user_level_service = UserLevelRepository(
        panel_id=1,
        panel_db='panel__test_panel',
        connection=connection,
    )
    assert user_level_service.get_assigned_level_for_user(users_spent).discount == percent


@pytest.mark.parametrize('panel_id, result', [[1, True], [2, False], [3, False]])
def test_is_levels_module_active(service_sync_checker_initial, panel_id, result, connection):
    user_level_service = UserLevelRepository(
        panel_id=panel_id,
        panel_db='panel__test_panel',
        connection=connection,
    )
    assert user_level_service.is_user_level_system_enabled() == result


@pytest.mark.parametrize(
    'insert_sync_tasks', [True, False],
)
def test_service_sync_checker_run_do_insert(
        insert_sync_tasks,
        provider_with_services,
        connection,
):
    """
    Service 1 – valid rate, no discount, no custom rate
    Service 2 – valid rate, custom rate with fixed price
    Service 3 – valid rate, custom rate with percentage
    Service 4 – invalid rate, no discount, no custom rate
    """
    kafka_producer = MagicMock()
    main(insert_sync_tasks=insert_sync_tasks, kafka_producer=kafka_producer)

    sync_tasks = [
        pydantic_core.from_json(call.args[1])
        for call in kafka_producer.produce.call_args_list
        if call.args[0] == KafkaTopics.PANEL_SERVICE_UPDATES
    ]
    if insert_sync_tasks:
        assert len(sync_tasks) == 1
        assert sync_tasks[0]['panel_id'] == 1
        assert sync_tasks[0]['provider_id'] == 1
        assert sync_tasks[0]['service_id'] == 1
        assert sync_tasks[0]['type'] == ServiceSyncType.SERVICE_SYNC_CHECKER
    else:
        assert len(sync_tasks) == 0

    error_logs = [
        call for call in kafka_producer.produce.call_args_list
        if call.args[0] == 'panel_service_sync_errors'
    ]
    assert len(error_logs) == 1

    unpacked_args = pydantic_core.from_json(error_logs[0].kwargs['value'])
    assert unpacked_args['panel_id'] == 2
    assert unpacked_args['service_id'] == 4
    assert unpacked_args['provider_id'] == 1
    assert unpacked_args['provider_service_id'] == 1
    assert unpacked_args['provider_rate'] == '3333.0000000'
    assert unpacked_args['provider_rate_counted'] == '333.0000'
    assert unpacked_args['additional_data'] == (
        '{"custom_rate_price":null,"custom_rate_percent":null,"user_discount":0,"user_level_discount":0,'
        '"provider_service_price":"333.0000","panel_act":1,"panel_auto_status":0,"provider_act":1,'
        '"provider_service_hidden_for_users":0,"user_allow_hidden_services":0,'
        '"panel_cancel":0,"panel_auto_cancel":0,"provider_cancel":0,'
        '"panel_refill_type":0,"panel_refill_days":null,"panel_auto_refill":0,'
        '"provider_refill_type":0,"provider_refill_days":null}'
    )


def test_service_sync_checker_run_detects_refill_mismatch(
        provider_with_refill_mismatch_service,
        connection,
):
    kafka_producer = MagicMock()
    main(insert_sync_tasks=True, kafka_producer=kafka_producer)

    refill_tasks = [
        task
        for task in (
            pydantic_core.from_json(call.args[1])
            for call in kafka_producer.produce.call_args_list
            if call.args[0] == KafkaTopics.PANEL_SERVICE_UPDATES
        )
        if task['service_id'] == 5
    ]
    assert len(refill_tasks) == 1
    assert refill_tasks[0]['panel_id'] == 1
    assert refill_tasks[0]['provider_id'] == 1

    logged_records = [
        pydantic_core.from_json(call.kwargs['value'])
        for call in kafka_producer.produce.call_args_list
        if call.args[0] == 'panel_service_sync_errors'
    ]
    refill_log = next(record for record in logged_records if record['service_id'] == 5)
    additional_data = pydantic_core.from_json(refill_log['additional_data'])
    assert additional_data['panel_refill_type'] == 0
    assert additional_data['panel_refill_days'] is None
    assert additional_data['panel_auto_refill'] == 1
    assert additional_data['provider_refill_type'] == 1
    assert additional_data['provider_refill_days'] == 30
