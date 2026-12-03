
from js import Object
from pyodide.ffi import to_js

from database import fetch_all, execute


async def cleanup_deleted_accounts(env):

    db = env.DB
    storage = env.RESUMES

    accounts = await fetch_all(
        db,
        """
        SELECT user_id, cursor
        FROM account_deletion_queue
        WHERE next_attempt_at <= unixepoch()
        ORDER BY next_attempt_at
        LIMIT 5
        """
    )

    for account in accounts:

        user_id = account["user_id"]
        prefix = f"resumes/{user_id}/"

        options = {
            "prefix": prefix,
            "limit": 20
        }

        if account["cursor"]:
            options["cursor"] = account["cursor"]

        try:
            result = await storage.list(
                to_js(
                    options,
                    dict_converter=Object.fromEntries
                )
            )

            keys = result.to_py()

            for item in keys["keys"]:
                name = item["name"]

                if name.startswith(prefix):
                    await storage.delete(name)

            if not keys["list_complete"]:
                await execute(
                    db,
                    """
                    UPDATE account_deletion_queue
                    SET cursor = ?,
                        next_attempt_at = unixepoch() + 300
                    WHERE user_id = ?
                    """,
                    keys["cursor"],
                    user_id
                )

            elif keys["keys"] or account["cursor"]:
                await execute(
                    db,
                    """
                    UPDATE account_deletion_queue
                    SET cursor = NULL,
                        next_attempt_at = unixepoch() + 900
                    WHERE user_id = ?
                    """,
                    user_id
                )

            else:
                await execute(
                    db,
                    """
                    DELETE FROM account_deletion_queue
                    WHERE user_id = ?
                    """,
                    user_id
                )

        except Exception:
            print("Account file cleanup failed")
