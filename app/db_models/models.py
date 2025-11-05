from datetime import datetime
from typing import Any, Dict, List

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import ForeignKey, Text, UniqueConstraint, desc
from sqlalchemy.orm import Mapped

db: SQLAlchemy = SQLAlchemy()

# mypy: ignore-errors


class Tweet(db.Model):  # type: ignore
    __tablename__ = "tweets"

    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    content: Mapped[str] = db.Column(Text, nullable=False)
    created_at: Mapped[datetime] = db.Column(db.DateTime, default=db.func.now())
    user_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey(column="users.id", ondelete="CASCADE"), nullable=False
    )

    user: Mapped["User"] = db.relationship("User", back_populates="tweets")

    likes: Mapped["Like"] = db.relationship(
        "Like", back_populates="tweet", cascade="all, delete-orphan"
    )

    medias: Mapped["Media"] = db.relationship(
        "Media", back_populates="tweet", cascade="all, delete-orphan"
    )

    def to_json(self) -> Dict:
        """
        Возвращает серилизованный объект твита
        :return: Dict
        """
        return {
            "id": self.id,
            "content": self.content,
            "attachments": [media.link for media in self.medias],  # noqa
            "author": {"id": self.user.id, "name": self.user.name},
            "likes": [
                {"user_id": like.user.id, "name": like.user.name}
                for like in self.likes  # noqa
            ],
        }


class User(db.Model):  # type: ignore
    __tablename__ = "users"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    name: Mapped[str] = db.Column(db.String(50), nullable=False)
    api: Mapped[str] = db.Column(db.String(255), nullable=False)

    tweets: Mapped["Tweet"] = db.relationship("Tweet", back_populates="user")

    likes: Mapped["Like"] = db.relationship(
        "Like", back_populates="user", cascade="all, delete-orphan"
    )

    # Кто на меня подписан
    followers_association: Mapped["User"] = db.relationship(
        "Follow", foreign_keys="Follow.following_id", back_populates="following_user"
    )

    # На кого я подписан
    followings_association: Mapped["User"] = db.relationship(
        "Follow", foreign_keys="Follow.follower_id", back_populates="follower_user"
    )

    @property
    def followers(self) -> List[Any]:
        """
        Список кто подписан
        :return: List
        """
        return [follow.follower_user for follow in self.followers_association]  # noqa

    @property
    def followings(self) -> List[Any]:
        """
        Список на кого подписан
        :return: List
        """
        return [follow.following_user for follow in self.followings_association]  # noqa

    @property
    def all_tweets(self) -> List[Any]:
        """
        Список всех твитов с теми, на кого подписан
        :return: List
        """
        user_ids = [self.id] + [
            follow.following_id for follow in self.followings_association  # noqa
        ]

        stmt = (
            db.select(Tweet)
            .filter(Tweet.user_id.in_(user_ids))
            .order_by(desc(Tweet.created_at))
        )

        all_tweets = db.session.scalars(stmt).all()

        return all_tweets

    def to_json(self) -> Dict:
        """
        Возвращает серилизованного пользователя
        :return: Dict
        """
        return {
            "id": self.id,
            "name": self.name,
            "followers": [
                {"id": follower.id, "name": follower.name}
                for follower in self.followers
            ],
            "following": [
                {"id": following.id, "name": following.name}
                for following in self.followings
            ],
        }


class Like(db.Model):  # type: ignore
    __tablename__ = "likes"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)
    user_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    tweet_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey("tweets.id", ondelete="CASCADE"), nullable=False
    )

    __table_args__ = (
        UniqueConstraint("user_id", "tweet_id", name="unique_user_like"),
        db.Index("idx_user_id", "user_id"),
        db.Index("idx_tweet_id", "tweet_id"),
    )

    user: Mapped["User"] = db.relationship("User", back_populates="likes")
    tweet: Mapped["Tweet"] = db.relationship("Tweet", back_populates="likes")


class Follow(db.Model):  # type: ignore
    __tablename__ = "follows"
    id: Mapped[int] = db.Column(db.Integer, primary_key=True)

    # кто подписан
    follower_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    # на кого подписан
    following_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )

    follower_user: Mapped["User"] = db.relationship(
        "User", foreign_keys=[follower_id], back_populates="followers_association"
    )

    following_user: Mapped["User"] = db.relationship(
        "User", foreign_keys=[following_id], back_populates="followings_association"
    )

    __table_args__ = (
        UniqueConstraint("follower_id", "following_id", name="unique_follows"),
        db.Index("idx_follower_id", "follower_id"),
        db.Index("idx_following_id", "following_id"),
    )


class Media(db.Model):  # type: ignore
    __tablename__ = "medias"

    id: Mapped[int] = db.Column(db.Integer, primary_key=True)

    link: Mapped[str] = db.Column(Text, nullable=False)

    tweet_id: Mapped[int] = db.Column(
        db.Integer, ForeignKey("tweets.id", ondelete="CASCADE")
    )

    tweet: Mapped["Tweet"] = db.relationship("Tweet", back_populates="medias")
