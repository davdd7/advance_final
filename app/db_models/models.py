from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Text, ForeignKey, UniqueConstraint, desc

db = SQLAlchemy()


class Tweet(db.Model):
    __tablename__ = "tweets"

    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(Text, nullable=False)
    created_at = db.Column(db.DateTime, default=db.func.now())
    user_id = db.Column(db.Integer,
                        ForeignKey(column="users.id", ondelete="CASCADE"),
                        nullable=False)

    user = db.relationship("User", back_populates="tweets")

    likes = db.relationship("Like", back_populates="tweet", cascade="all, delete-orphan")

    medias = db.relationship("Media", back_populates="tweet", cascade="all, delete-orphan")

    def to_json(self):
      print(self.user.name)
      return {
        "id": self.id,
        "content": self.content,
        "attachments": [
          media.link for media in self.medias
        ],
        "author": {
          "id": self.user.id,
          "name": self.user.name
        },
        "likes": [
          {
            "user_id": like.user.id,
            "name": like.user.name
          }
          for like in self.likes
        ]
      }




class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    api = db.Column(db.String(255), nullable=False)

    tweets = db.relationship("Tweet", back_populates="user")

    likes = db.relationship("Like", back_populates="user", cascade="all, delete-orphan")

    # Кто на меня подписан
    followers_association = db.relationship(
        "Follow",
        foreign_keys="Follow.following_id",
        back_populates="following_user"
    )

    # На кого я подписан
    followings_association = db.relationship(
      "Follow",
      foreign_keys="Follow.follower_id",
      back_populates="follower_user"
    )

    @property
    def followers(self):
      return [follow.follower_user for follow in self.followers_association]

    @property
    def followings(self):
      return [follow.following_user for follow in self.followings_association]

    @property
    def all_tweets(self):
      user_ids = [self.id] + [follow.following_id for follow in self.followings_association]
      
      stmt = db.select(Tweet).filter(
        Tweet.user_id.in_(user_ids)
      ).order_by(desc(Tweet.created_at))
      
      all_tweets = db.session.scalars(stmt).all()
      
      return all_tweets

    def to_json(self):
      return {
        "id": self.id,
        "name": self.name,
        "followers": [
          {
            "id": follower.id,
            "name": follower.name
          }
          for follower in self.followers
        ],
        "following": [
          {
            "id":following.id,
            "name":following.name
          }
          for following in self.followings
        ]
      }


class Like(db.Model):
    __tablename__ = "likes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False)
    tweet_id = db.Column(db.Integer, ForeignKey("tweets.id", ondelete="CASCADE"),
                         nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "tweet_id",
            name="unique_user_like"
        ),
        db.Index("idx_user_id", "user_id"),
        db.Index("idx_tweet_id", "tweet_id")
    )

    user = db.relationship("User", back_populates="likes")
    tweet = db.relationship("Tweet", back_populates="likes")


class Follow(db.Model):
    __tablename__ = "follows"
    id = db.Column(db.Integer, primary_key=True)

    # кто подписан
    follower_id = db.Column(
        db.Integer,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    # на кого подписан
    following_id = db.Column(
        db.Integer,
        ForeignKey(
            "users.id",
            ondelete="CASCADE"
        ),
        nullable=False
    )

    follower_user = db.relationship(
      "User",
      foreign_keys=[follower_id],
      back_populates="followers_association"

    )

    following_user = db.relationship(
      "User",
      foreign_keys=[following_id],
      back_populates="followings_association"
    )

    __table_args__ = (
        UniqueConstraint(
        "follower_id",
        "following_id",
        name="unique_follows"
        ),
        db.Index("idx_follower_id", "follower_id"),
        db.Index("idx_following_id", "following_id")
    )


class Media(db.Model):
    __tablename__ = "medias"

    id = db.Column(db.Integer, primary_key=True)

    link = db.Column(Text, nullable=False)

    tweet_id = db.Column(db.Integer, ForeignKey("tweets.id", ondelete="CASCADE"))

    tweet = db.relationship("Tweet", back_populates="medias")

