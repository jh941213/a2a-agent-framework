"""Database initialization script with sample data"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.core.database import init_db, AsyncSessionLocal
from src.models.db_models import UserDB, RoleDB, ToolDB
from src.core.auth import get_password_hash


async def create_sample_data():
    """Create sample users, roles, and tools"""
    async with AsyncSessionLocal() as session:
        print("[InitDB] Creating roles...")

        admin_role = RoleDB(
            name="admin",
            description="Administrator with full access",
        )
        researcher_role = RoleDB(
            name="researcher",
            description="Researcher with web search capabilities",
        )
        analyst_role = RoleDB(
            name="data_analyst",
            description="Data analyst with data query capabilities",
        )
        basic_role = RoleDB(
            name="basic_user",
            description="Basic user with limited access",
        )

        session.add_all([admin_role, researcher_role, analyst_role, basic_role])
        await session.flush()

        print("[InitDB] Creating tools...")

        time_tool = ToolDB(
            name="get_current_time",
            description="Get current time in specified timezone",
            endpoint="/tools/execute",
        )
        search_tool = ToolDB(
            name="web_search",
            description="Search the web using Tavily",
            endpoint="/tools/execute",
        )
        query_tool = ToolDB(
            name="database_query",
            description="Query database for analytics",
            endpoint="/tools/execute",
        )
        deploy_tool = ToolDB(
            name="deploy_service",
            description="Deploy service to production",
            endpoint="/tools/execute",
        )

        session.add_all([time_tool, search_tool, query_tool, deploy_tool])
        await session.flush()

        print("[InitDB] Assigning tools to roles...")

        basic_role.tools.append(time_tool)

        researcher_role.tools.extend([time_tool, search_tool])

        analyst_role.tools.extend([time_tool, search_tool, query_tool])

        admin_role.tools.extend([time_tool, search_tool, query_tool, deploy_tool])

        print("[InitDB] Creating users...")

        admin_user = UserDB(
            username="admin",
            email="admin@example.com",
            password_hash=get_password_hash("admin123"),
            is_active=True,
        )
        admin_user.roles.append(admin_role)

        researcher_user = UserDB(
            username="researcher",
            email="researcher@example.com",
            password_hash=get_password_hash("researcher123"),
            is_active=True,
        )
        researcher_user.roles.append(researcher_role)

        analyst_user = UserDB(
            username="analyst",
            email="analyst@example.com",
            password_hash=get_password_hash("analyst123"),
            is_active=True,
        )
        analyst_user.roles.append(analyst_role)

        basic_user = UserDB(
            username="user",
            email="user@example.com",
            password_hash=get_password_hash("user123"),
            is_active=True,
        )
        basic_user.roles.append(basic_role)

        session.add_all([admin_user, researcher_user, analyst_user, basic_user])

        await session.commit()

        print("[InitDB] Sample data created successfully!")
        print("\nSample Users:")
        print("  admin / admin123 (all tools)")
        print("  researcher / researcher123 (time, search)")
        print("  analyst / analyst123 (time, search, query)")
        print("  user / user123 (time only)")


async def main():
    """Initialize database and create sample data"""
    print("[InitDB] Initializing database schema...")
    await init_db()
    print("[InitDB] Database schema initialized")

    await create_sample_data()


if __name__ == "__main__":
    asyncio.run(main())
