"""
Task Manager CLI
Usage: python cli.py <command> [options]
"""
import argparse
import sys
import requests

BASE_URL = "http://127.0.0.1:8002/api"


# -- display helpers --

def show_task(task):
    print(f"\n ID       : {task['id']}")
    print(f" Title    : {task['title']}")
    print(f" Desc     : {task.get('description') or '-'}")
    print(f" Status   : {task['status']}")
    print(f" Priority : {task['priority']}")
    print(f" Due Date : {task.get('due_date') or '-'}")
    print(f" Created  : {task['created_at']}")
    print()


def show_tasks(tasks):
    if not tasks:
        print("No tasks found.")
        return
    print(f"\n{'ID':<5} {'TITLE':<30} {'STATUS':<15} {'PRIORITY':<10} {'DUE DATE'}")
    print("-" * 75)
    for t in tasks:
        print(f"{t['id']:<5} {t['title'][:28]:<30} {t['status']:<15} {t['priority']:<10} {t.get('due_date') or '-'}")
    print()


def handle_response(resp):
    try:
        data = resp.json()
    except Exception:
        print(f"Error: unexpected server response (status {resp.status_code})")
        sys.exit(1)

    if not resp.ok:
        if isinstance(data, dict):
            for field, msgs in data.items():
                err = msgs if isinstance(msgs, str) else ', '.join(msgs)
                print(f"Error [{field}]: {err}")
        else:
            print(f"Error: {data}")
        sys.exit(1)

    return data


# -- commands --

def cmd_list(args):
    params = {}
    if args.status:   params["status"]   = args.status
    if args.priority: params["priority"] = args.priority

    resp  = requests.get(f"{BASE_URL}/tasks/", params=params)
    tasks = handle_response(resp)

    if isinstance(tasks, dict):
        tasks = tasks.get("results", tasks)

    print(f"\nFound {len(tasks)} task(s):")
    show_tasks(tasks)


def cmd_get(args):
    resp = requests.get(f"{BASE_URL}/tasks/{args.id}/")
    task = handle_response(resp)
    show_task(task)


def cmd_create(args):
    payload = {
        "title":       args.title,
        "description": args.description or "",
        "status":      args.status or "pending",
        "priority":    args.priority or "medium",
    }
    if args.due_date:
        payload["due_date"] = args.due_date

    resp = requests.post(f"{BASE_URL}/tasks/", json=payload)
    task = handle_response(resp)
    print(f"Task created (ID: {task['id']})")
    show_task(task)


def cmd_update(args):
    payload = {}
    if args.title:       payload["title"]       = args.title
    if args.description: payload["description"] = args.description
    if args.status:      payload["status"]      = args.status
    if args.priority:    payload["priority"]    = args.priority
    if args.due_date:    payload["due_date"]    = args.due_date

    if not payload:
        print("Error: provide at least one field to update.")
        sys.exit(1)

    resp = requests.patch(f"{BASE_URL}/tasks/{args.id}/", json=payload)
    task = handle_response(resp)
    print(f"Task {args.id} updated.")
    show_task(task)


def cmd_complete(args):
    resp = requests.patch(f"{BASE_URL}/tasks/{args.id}/complete/")
    task = handle_response(resp)
    print(f"Task {args.id} marked as completed.")
    show_task(task)


def cmd_incomplete(args):
    resp = requests.patch(f"{BASE_URL}/tasks/{args.id}/incomplete/")
    task = handle_response(resp)
    print(f"Task {args.id} marked as pending.")
    show_task(task)


def cmd_delete(args):
    resp = requests.delete(f"{BASE_URL}/tasks/{args.id}/")
    if resp.status_code == 204:
        print(f"Task {args.id} deleted.")
        return
    handle_response(resp)


# -- parser --

def build_parser():
    parser = argparse.ArgumentParser(
        prog="task-cli",
        description="manage your tasks from the terminal."
    )
    sub = parser.add_subparsers(dest="command", metavar="command")
    sub.required = True

    # list
    p_list = sub.add_parser("list", help="list all tasks")
    p_list.add_argument("--status",   choices=["pending", "in_progress", "completed"])
    p_list.add_argument("--priority", choices=["low", "medium", "high"])
    p_list.set_defaults(func=cmd_list)

    # get
    p_get = sub.add_parser("get", help="get a task by ID")
    p_get.add_argument("id", type=int)
    p_get.set_defaults(func=cmd_get)

    # create
    p_create = sub.add_parser("create", help="create a new task")
    p_create.add_argument("--title",       required=True)
    p_create.add_argument("--description", default="")
    p_create.add_argument("--status",      choices=["pending", "in_progress", "completed"], default="pending")
    p_create.add_argument("--priority",    choices=["low", "medium", "high"],               default="medium")
    p_create.add_argument("--due-date",    dest="due_date", metavar="YYYY-MM-DD")
    p_create.set_defaults(func=cmd_create)

    # update
    p_update = sub.add_parser("update", help="update a task")
    p_update.add_argument("id", type=int)
    p_update.add_argument("--title")
    p_update.add_argument("--description")
    p_update.add_argument("--status",   choices=["pending", "in_progress", "completed"])
    p_update.add_argument("--priority", choices=["low", "medium", "high"])
    p_update.add_argument("--due-date", dest="due_date", metavar="YYYY-MM-DD")
    p_update.set_defaults(func=cmd_update)

    # complete / incomplete
    p_c = sub.add_parser("complete",   help="mark a task as completed")
    p_c.add_argument("id", type=int)
    p_c.set_defaults(func=cmd_complete)

    p_i = sub.add_parser("incomplete", help="mark a task as pending")
    p_i.add_argument("id", type=int)
    p_i.set_defaults(func=cmd_incomplete)

    # delete
    p_del = sub.add_parser("delete", help="delete a task")
    p_del.add_argument("id", type=int)
    p_del.set_defaults(func=cmd_delete)

    return parser


def main():
    parser = build_parser()
    args   = parser.parse_args()
    try:
        args.func(args)
    except requests.exceptions.ConnectionError:
        print("Error: can't connect to the API — is the server running?")
        sys.exit(1)


if __name__ == "__main__":
    main()