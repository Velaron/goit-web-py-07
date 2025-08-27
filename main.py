import argparse
from datetime import datetime
from database import SessionLocal
from models import Base
from sqlalchemy.inspection import inspect
from sqlalchemy import Integer, Float, Date, DateTime, Boolean

session = SessionLocal()
model_map = {mapper.class_.__name__: mapper.class_ for mapper in Base.registry.mappers}


def get_columns(cls):
    return [c for c in inspect(cls).columns if c.key != "id"]


def convert_value(col, value):
    if value is None:
        return None
    col_type = col.type
    if isinstance(col_type, Integer):
        return int(value)
    if isinstance(col_type, Float):
        return float(value)
    if isinstance(col_type, Boolean):
        return value.lower() in ("1", "true", "yes")
    if isinstance(col_type, Date):
        return datetime.strptime(value, "%Y-%m-%d").date()
    if isinstance(col_type, DateTime):
        try:
            return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")
        except ValueError:
            return datetime.strptime(value, "%Y-%m-%d")
    return value


def create(model_name, **kwargs):
    cls = model_map[model_name]
    required = [c.key for c in inspect(cls).columns if not c.nullable and c.default is None and not c.autoincrement]
    missing = [r for r in required if r not in kwargs]
    if missing:
        print(f"Missing required fields for {model_name}: {', '.join(missing)}")
        return
    obj = cls(**kwargs)
    session.add(obj)
    session.commit()
    print(f"Created {model_name}: {obj.id} -> {obj.__dict__}")


def list_all(model_name, **_):
    cls = model_map[model_name]
    objs = session.query(cls).all()
    for obj in objs:
        print(f"{obj.id}: {obj.__dict__}")


def update(model_name, obj_id, **kwargs):
    if not obj_id:
        print("Missing --id for update")
        return
    if not kwargs:
        print("No fields provided for update")
        return
    cls = model_map[model_name]
    obj = session.get(cls, obj_id)
    if not obj:
        print("Not found")
        return
    for key, value in kwargs.items():
        if hasattr(obj, key):
            setattr(obj, key, value)
    session.commit()
    print(f"Updated {model_name} {obj_id}")


def remove(model_name, obj_id, **_):
    if not obj_id:
        print("Missing --id for remove")
        return
    cls = model_map[model_name]
    obj = session.get(cls, obj_id)
    if not obj:
        print("Not found")
        return
    session.delete(obj)
    session.commit()
    print(f"Removed {model_name} {obj_id}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-a", "--action", choices=["create", "list", "update", "remove"], required=True)
    parser.add_argument("-m", "--model", choices=model_map.keys(), required=True)
    parser.add_argument("--id", type=int)

    args, unknown = parser.parse_known_args()
    cls = model_map[args.model]
    columns = get_columns(cls)

    for col in columns:
        parser.add_argument(f"--{col.key}")

    args = parser.parse_args()
    kwargs = {}
    for col in columns:
        raw_val = getattr(args, col.key)
        if raw_val is not None:
            kwargs[col.key] = convert_value(col, raw_val)

    dispatch = {
        "create": lambda: create(args.model, **kwargs),
        "list": lambda: list_all(args.model),
        "update": lambda: update(args.model, args.id, **kwargs),
        "remove": lambda: remove(args.model, args.id),
    }

    dispatch[args.action]()


if __name__ == "__main__":
    main()
