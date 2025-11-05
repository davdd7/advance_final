from app.db_models.models import Follow, Tweet, User, db

user_1 = User(name="Ваня1", api="test")
user_2 = User(name="Петя2", api="user2")
user_3 = User(name="Стёпа3", api="user3")

data_list_user = [user_1, user_2, user_3]


def create_temp_dev_data() -> None:
    """
    Создаются данные для дева и для проверки ДЗ
    :return: None
    """
    db.session.add_all(data_list_user)
    db.session.flush()
    tweet_1 = Tweet(content="Hi there, i`m first tweet!", user_id=user_1.id)

    follow_1 = Follow(follower_id=user_3.id, following_id=user_1.id)
    db.session.add_all([tweet_1, follow_1])
    db.session.commit()
