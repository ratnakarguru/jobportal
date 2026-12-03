
from fastapi import Request


async def get_db(request: Request):
    return request.scope["env"].DB


def prepare(db, query, *params):
    statement = db.prepare(query)

    if params:
        statement = statement.bind(*params)

    return statement


async def fetch_one(db, query, *params):
    result = await prepare(db, query, *params).first()

    if result is None:
        return None

    return result.to_py() if hasattr(result, "to_py") else result


async def fetch_all(db, query, *params):
    result = await prepare(db, query, *params).all()

    rows = result.results

    return rows.to_py() if hasattr(rows, "to_py") else rows


async def execute(db, query, *params):
    result = await prepare(db, query, *params).run()

    return result.to_py() if hasattr(result, "to_py") else result
