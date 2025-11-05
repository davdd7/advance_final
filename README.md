## Twitter-like бэкенд
### Предварительно заполните файл .env (.env.example во вложении)
### Запуск разработки:
Создайте контейнер для разработки. Для этого запустите команду:
```
docker-compose -f docker-compose.dev.yml up
```

Он автоматически свяжет локальный компьютер с контейнером. Можно вносить 
изменения и они будут прогружаться в контейнере

При добавлении других документов и файлов - желательно перезапускать контейнер:
```
docker-compose -f docker-compose.dev.yml down
docker-compose -f docker-compose.dev.yml up --build
```

В соседнем терминале после изменений можете проверить себя линтерами и исправить код по необходимости:
```
# black
docker-compose -f docker-compose.dev.yml exec app-dev black --diff . 

# flake8
docker-compose -f docker-compose.dev.yml exec app-dev flake8 .

# isort
docker-compose -f docker-compose.dev.yml exec app-dev isort --diff .

# mypy
docker-compose -f docker-compose.dev.yml exec app-dev mypy ./app
```

### Для запуска prod-окружения
Запустите команду

```
docker-compose up
```