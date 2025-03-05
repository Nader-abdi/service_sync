import subprocess


def is_one_instance_running(script_name: str) -> bool:  # pragma: no cover
    process_list = subprocess.check_output('ps aux | grep python', shell=True)
    tasks = process_list.decode('utf-8').split('\n')
    task_count = 0
    for task in tasks:
        if str(task).find(script_name) != -1:
            task_count += 1

        if task_count > 2:
            return False
    return True
