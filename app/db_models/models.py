from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Text, ForeignKey, UniqueConstraint

db = SQLAlchemy()


class Tweet(db.Model):
    __tablename__ = "tweets"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(Text, nullable=False)
    user_id = db.Column(db.Integer,
                        ForeignKey(column="users.id", ondelete="CASCADE"),
                        nullable=False, index=True)

    user = db.relationship("User", back_populates="tweets")

    likes = db.relationship("Like", back_populates="tweet")


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    api = db.Column(db.String(255), nullable=False)

    tweets = db.relationship("Tweet", back_populates="user")

    likes = db.relationship("Like", back_populates="user")

    followers_association = db.relationship(
        "Follow",
        foreign_keys="Follow.following_id",
        back_populates=""
    )


class Like(db.model):
    __tablename__ = "likes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False, index=True)
    tweet_id = db.Column(db.Integer, ForeignKey("tweets.id", ondelete="CASCADE"),
                         nullable=False, index=True)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "tweet_id",
            name="unique_user_like"
        ),
    )

    user = db.relationship("User", back_populates="likes")
    tweet = db.relationship("Tweet", back_populates="likes")


class Follow(db.Model):
    __tablename__ = "follows"
    id = db.Column(db.Integer, primary_key=True)
    follower_id = db.Column(
        db.Integer,
        ForeignKey(
            "user.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        Index=True
    )
    following_id = db.Column(
        db.Integer,
        ForeignKey(
            "user.id",
            ondelete="CASCADE"
        ),
        nullable=False,
        Index=True
    )

    __table_args__ = (
        UniqueConstraint(
        "follower_id",
        "following_id",
        name="unique_follows"
        ),
    )

