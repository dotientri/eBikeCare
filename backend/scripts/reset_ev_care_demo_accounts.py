"""Replace all user/branch records with EV Care's local demo configuration."""

import argparse
import asyncio
import os
from datetime import datetime, timezone
from uuid import uuid4

from pwdlib import PasswordHash
from sqlalchemy import text
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.demo_accounts import DEMO_ACCOUNTS
from app.core.demo_branches import DEMO_BRANCHES
from app.database.models.store_db import StoreModel
from app.database.models.user_db import UserModel
from app.database.session import engine


async def reset_demo_data(password: str) -> None:
    password_hash = PasswordHash.recommended().hash(password)
    now = datetime.now(timezone.utc)

    async with AsyncSession(engine, expire_on_commit=False) as session:
        async with session.begin():
            for table in (
                "service_details",
                "invoice_payments",
                "repair_evidences",
                "services_log",
                "maintenance_reminders",
                "support_requests",
                "appointments",
                "vehicles",
                "store_inventory",
                "part_reviews",
                "users",
                "stores",
            ):
                await session.exec(text(f"DELETE FROM {table}"))

            stores = [
                StoreModel(**branch, created_at=now)
                for branch in DEMO_BRANCHES
            ]
            session.add_all(stores)
            await session.flush()

            accounts = []
            for email, name, role, branch_index in DEMO_ACCOUNTS:
                store_id = (
                    stores[branch_index].id
                    if branch_index is not None
                    else None
                )
                accounts.append(
                    UserModel(
                        id=uuid4(),
                        full_name=name,
                        email=email,
                        password_hash=password_hash,
                        role=role,
                        is_active=True,
                        is_verified=True,
                        store_id=store_id,
                        created_at=now,
                    )
                )
            session.add_all(accounts)

    print(f"Created {len(DEMO_BRANCHES)} EV Care demo branches and {len(DEMO_ACCOUNTS)} accounts.")
    for email, _, role, branch_index in DEMO_ACCOUNTS:
        branch = (
            f"branch-{branch_index + 1:02d}"
            if branch_index is not None
            else "-"
        )
        print(f"{role:12} {email:38} {branch}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=(
            "Delete all current users and customer/business records, then create "
            "the 22 EV Care demo accounts and 10 demo branches."
        )
    )
    parser.add_argument(
        "--confirm-delete-all-users-and-records",
        action="store_true",
        help="Required because all user-linked records and all current stores are deleted.",
    )
    args = parser.parse_args()
    if not args.confirm_delete_all_users_and_records:
        parser.error("Pass --confirm-delete-all-users-and-records to proceed.")

    password = os.getenv("DEMO_ACCOUNT_PASSWORD", "")
    if len(password) < 12:
        parser.error("Set DEMO_ACCOUNT_PASSWORD to at least 12 characters.")

    async def run() -> None:
        try:
            await reset_demo_data(password)
        finally:
            await engine.dispose()

    asyncio.run(run())


if __name__ == "__main__":
    main()
