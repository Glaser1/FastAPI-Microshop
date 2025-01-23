import asyncio

from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from utils.db_helper import db_helper
from api_v1.users.models import User, Profile, Post


async def create_user(session: AsyncSession, username: str) -> User:
    user = User(username=username)
    session.add(user)
    await session.commit()
    return user


async def get_user_by_id(session: AsyncSession, username: str) -> User | None:
    stmt = select(User).where(User.username == username)
    user: User | None = await session.scalar(stmt)
    return user


async def create_user_profile(
    session: AsyncSession, user_id: int, first_name: str | None = None, last_name: str | None = None
) -> Profile:

    profile = Profile(first_name=first_name, last_name=last_name, user_id=user_id)
    session.add(profile)
    await session.commit()
    return profile


async def show_users_with_profiles(session: AsyncSession):
    stmt = select(User).options(joinedload(User.profile)).order_by(User.id)
    users = await session.scalars(stmt)
    for user in users:
        print(user)
        print(user.profile.first_name)


async def create_posts(session: AsyncSession, user_id, *posts_titles: str) -> list[Post]:
    posts = [Post(title=title, user_id=user_id) for title in posts_titles]
    session.add_all(posts)
    await session.commit()
    print(posts)
    return posts


async def get_users_with_posts_and_profiles(session: AsyncSession):
    stmt = select(User).options(selectinload(User.posts), joinedload(User.profile)).order_by(User.id)
    users = await session.scalars(stmt)

    for user in users:
        print("**" * 10)
        print(user, user.profile and user.profile.first_name)
        for post in user.posts:
            print("-", post)


async def get_posts_with_authors(session: AsyncSession):
    stmt = select(Post).order_by(Post.id).options(joinedload(Post.user))
    posts = await session.scalars(stmt)

    for post in posts:
        print("post", post)
        print("author", post.user)


async def get_profiles_with_users_and_users_with_posts(session: AsyncSession):
    stmt = (
        select(Profile)
        .join(Profile.user)
        .options(joinedload(Profile.user).selectinload(User.posts))
        .order_by(Profile.id)
        .where(User.username == "john")
    )
    profiles = await session.scalars(stmt)

    for profile in profiles:
        print(profile.first_name, profile.user)
        print(profile.user.posts)


async def main_relations(session: AsyncSession):
    async with db_helper.session_factory() as session:
        await create_user(session=session, username="john")
        await create_user(session=session, username="sam")
        await create_user(session=session, username="alice")
        user_sam = await get_user_by_id(session=session, username="sam")
        user_john = await get_user_by_id(session=session, username="john")
        await create_user_profile(
            session=session,
            user_id=user_john.id,
            first_name="John",
        )
        await create_user_profile(session=session, user_id=user_sam.id, first_name="Sam", last_name="White")

        await get_user_by_id(session=session, username="bob")
        await show_users_with_profiles(session=session)
        await create_posts(session, user_john.id, "SQLA 2.0", "SQLA Joins")
        await create_posts(session, user_sam.id, "FastAPI Intro", "FastAPI Advanced", "FastAPI More")
        await get_users_with_posts_and_profiles(session=session)
        await get_profiles_with_users_and_users_with_posts(session=session)


async def main():
    async with db_helper.session_factory() as session:
        # await main_relations(session=session)
        pass


if __name__ == "__main__":
    asyncio.run(main())
