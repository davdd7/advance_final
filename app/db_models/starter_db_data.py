from app.db_models.models import User, Tweet, Follow

user_1 = User(name="Ваня1", api="test")
user_2 = User(name="Петя2", api="user2")
user_3 = User(name="Стёпа3", api="user3")

tweet_1 = Tweet(content="Hi there, i`m first tweet!", user_id=1)

follow_1 = Follow(follower_id=3, following_id=1)

data_list = [user_1, user_2, user_3, tweet_1, follow_1]
