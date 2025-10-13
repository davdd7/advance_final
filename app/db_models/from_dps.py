from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from sqlalchemy import BigInteger, Integer, String, Text, Boolean, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

db = SQLAlchemy()


class User(db.Model):
    """
    Модель пользователя
    """
    __tablename__ = 'users'

    id = db.Column(BigInteger, primary_key=True)
    username = db.Column(String(50), unique=True, nullable=False, index=True)
    email = db.Column(String(255), unique=True, nullable=False)
    password_hash = db.Column(String(255), nullable=False)
    display_name = db.Column(String(100))
    bio = db.Column(Text)
    avatar_url = db.Column(String(500))
    followers_count = db.Column(Integer, default=0)
    following_count = db.Column(Integer, default=0)
    created_at = db.Column(DateTime(timezone=True), server_default=func.now())
    updated_at = db.Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    is_verified = db.Column(Boolean, default=False)
    is_active = db.Column(Boolean, default=True)

    # СВЯЗИ:

    # One-to-Many: Один пользователь -> много твитов
    # back_populates создает двустороннюю связь с Tweet.user
    tweets = db.relationship('Tweet', back_populates='user',
                             cascade='all, delete-orphan', lazy='dynamic')

    # One-to-Many: Один пользователь -> много медиа
    media = db.relationship('Media', back_populates='user',
                            cascade='all, delete-orphan', lazy='dynamic')

    # One-to-Many: Один пользователь -> много лайков
    likes = db.relationship('Like', back_populates='user',
                            cascade='all, delete-orphan', lazy='dynamic')

    # Many-to-Many для подписок через ассоциативную таблицу Follow
    # Подписки (кто на меня подписан)
    followers_association = db.relationship(
        'Follow',
        foreign_keys='Follow.following_id',  # Связь через following_id (я - тот, на кого подписались)
        back_populates='following_user',  # Связь с Follow.following_user
        cascade='all, delete-orphan',
        lazy='dynamic'
    )

    # Мои подписки (на кого я подписан)
    following_association = db.relationship(
        'Follow',
        foreign_keys='Follow.follower_id',  # Связь через follower_id (я - тот, кто подписался)
        back_populates='follower_user',  # Связь с Follow.follower_user
        cascade='all, delete-orphan',
        lazy='dynamic'
    )

    def __repr__(self):
        return f'<User {self.username}>'


class Tweet(db.Model):
    """
    Модель твита
    """
    __tablename__ = 'tweets'

    id = db.Column(BigInteger, primary_key=True)
    user_id = db.Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    content = db.Column(Text, nullable=False)
    likes_count = db.Column(Integer, default=0)
    retweets_count = db.Column(Integer, default=0)
    replies_count = db.Column(Integer, default=0)
    created_at = db.Column(DateTime(timezone=True), server_default=func.now())
    updated_at = db.Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    parent_tweet_id = db.Column(BigInteger, ForeignKey('tweets.id', ondelete='CASCADE'))
    is_public = db.Column(Boolean, default=True)

    # СВЯЗИ:

    # Many-to-One: Много твитов -> один пользователь
    # back_populates ссылается на User.tweets
    user = db.relationship('User', back_populates='tweets')

    # One-to-Many: Один твит -> много медиа
    media = db.relationship('Media', back_populates='tweet',
                            cascade='all, delete-orphan', lazy='dynamic')

    # One-to-Many: Один твит -> много лайков
    likes = db.relationship('Like', back_populates='tweet',
                            cascade='all, delete-orphan', lazy='dynamic')

    # Self-referential: Родительский твит для реплаев
    # remote_side=[id] указывает, что связь на самого себя
    parent_tweet = db.relationship('Tweet', remote_side=[id],
                                   back_populates='replies')

    # Обратная ссылка для реплаев
    replies = db.relationship('Tweet', back_populates='parent_tweet',
                              cascade='all, delete-orphan', lazy='dynamic')

    def __repr__(self):
        return f'<Tweet {self.id} by User {self.user_id}>'


class Media(db.Model):
    """
    Модель медиафайлов
    """
    __tablename__ = 'media'

    id = db.Column(BigInteger, primary_key=True)
    tweet_id = db.Column(BigInteger, ForeignKey('tweets.id', ondelete='CASCADE'), nullable=False, index=True)
    user_id = db.Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    file_url = db.Column(String(500), nullable=False)
    file_type = db.Column(String(50), nullable=False)  # 'image', 'video', 'gif'
    mime_type = db.Column(String(100))
    file_size = db.Column(BigInteger)
    duration = db.Column(Integer)  # для видео
    thumbnail_url = db.Column(String(500))
    created_at = db.Column(DateTime(timezone=True), server_default=func.now())

    # СВЯЗИ:

    # Many-to-One: Медиа -> твит
    tweet = db.relationship('Tweet', back_populates='media')

    # Many-to-One: Медиа -> пользователь
    user = db.relationship('User', back_populates='media')

    def __repr__(self):
        return f'<Media {self.id} for Tweet {self.tweet_id}>'


class Like(db.Model):
    """
    Модель лайков (связующая таблица User-Tweet Many-to-Many)
    """
    __tablename__ = 'likes'

    id = db.Column(BigInteger, primary_key=True)
    user_id = db.Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    tweet_id = db.Column(BigInteger, ForeignKey('tweets.id', ondelete='CASCADE'), nullable=False, index=True)
    created_at = db.Column(DateTime(timezone=True), server_default=func.now())

    # Уникальный constraint - один пользователь может лайкнуть твит только один раз
    __table_args__ = (UniqueConstraint('user_id', 'tweet_id', name='unique_user_tweet_like'),)

    # СВЯЗИ:

    # Many-to-One: Лайк -> пользователь
    user = db.relationship('User', back_populates='likes')

    # Many-to-One: Лайк -> твит
    tweet = db.relationship('Tweet', back_populates='likes')

    def __repr__(self):
        return f'<Like User {self.user_id} -> Tweet {self.tweet_id}>'


class Follow(db.Model):
    """
    Модель подписок (связующая таблица User-User Many-to-Many)
    """
    __tablename__ = 'follows'

    id = db.Column(BigInteger, primary_key=True)
    follower_id = db.Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    following_id = db.Column(BigInteger, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    created_at = db.Column(DateTime(timezone=True), server_default=func.now())

    # Уникальный constraint - нельзя подписаться дважды
    __table_args__ = (UniqueConstraint('follower_id', 'following_id', name='unique_followership'),)

    # СВЯЗИ:

    # Many-to-One: Подписка -> пользователь который подписывается
    follower_user = db.relationship('User', foreign_keys=[follower_id],
                                    back_populates='following_association')

    # Many-to-One: Подписка -> пользователь на которого подписываются
    following_user = db.relationship('User', foreign_keys=[following_id],
                                     back_populates='followers_association')

    def __repr__(self):
        return f'<Follow User {self.follower_id} -> User {self.following_id}>'