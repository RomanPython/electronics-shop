import pandas as pd
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.contrib.auth import get_user_model
from blog.models import Post, Comment, Like
import random
from datetime import datetime, timedelta

User = get_user_model()


class Command(BaseCommand):
    help = 'Импорт комментариев, лайков и просмотров для блога из Excel'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, help='Путь к Excel-файлу')
        parser.add_argument('--type', type=str, choices=['comments', 'likes', 'views'],
                            default='comments', help='Тип данных: comments, likes, views')

    def handle(self, *args, **options):
        path = options['path']
        data_type = options['type']

        if data_type == 'comments':
            self.import_comments(path)
        elif data_type == 'likes':
            self.import_likes(path)
        elif data_type == 'views':
            self.import_views(path)

    def import_comments(self, path):
        df = pd.read_excel(path, sheet_name=0)

        comments_to_create = []
        skipped_no_post = 0

        for _, row in df.iterrows():
            post_title = str(row['post_title']).strip()
            email = str(row['email']).strip()
            text = str(row['text']).strip()

            # Найти пост по названию
            post = Post.objects.filter(title__iexact=post_title).first()
            if not post:
                self.stdout.write(self.style.WARNING(f'Пост не найден: {post_title}'))
                skipped_no_post += 1
                continue

            # Найти или создать пользователя
            user, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    'username': email,
                    'firstname': '',
                    'lastname': '',
                    'phone': f'70000{User.objects.count() + 1:06d}',
                }
            )

            # Парсинг даты из Excel
            created_at = row['created_at']

            # Если это строка, парсим вручную
            if isinstance(created_at, str):
                try:
                    created_at = pd.to_datetime(created_at, format='%d.%m.%Y %H:%M')
                except:
                    try:
                        created_at = pd.to_datetime(created_at)
                    except:
                        self.stdout.write(self.style.WARNING(f'Не удалось распарсить дату: {created_at}'))
                        continue
            elif pd.isna(created_at):
                self.stdout.write(self.style.WARNING('Дата пустая, пропускаем'))
                continue

            author_name = user.get_full_name() or user.username

            comments_to_create.append(
                Comment(
                    post=post,
                    author_name=author_name,
                    text=text,
                    created=created_at,
                )
            )

        Comment.objects.bulk_create(comments_to_create, ignore_conflicts=False)

        self.stdout.write(
            self.style.SUCCESS(
                f'Импортировано комментариев: {len(comments_to_create)}\n'
                f'Пропущено (нет поста): {skipped_no_post}'
            )
        )

    def import_likes(self, path=None):
        posts = Post.objects.all()
        users = User.objects.filter(email__contains='@example.com')

        if not users.exists():
            self.stdout.write(self.style.ERROR('❌ Пользователи user1-user90@example.com не найдены!'))
            return

        likes_to_create = []
        user_list = list(users)

        for post in posts:
            num_likes = random.randint(10, 35)

            selected_users = random.sample(user_list, min(num_likes, len(user_list)))

            for user in selected_users:
                start_date = datetime(2025, 1, 1, 8, 0, 0)
                end_date = datetime(2026, 1, 8, 23, 59, 0)
                days_diff = (end_date - start_date).days

                random_days = random.randint(0, days_diff)
                random_hours = random.randint(0, 23)
                random_minutes = random.randint(0, 59)

                created_at = start_date + timedelta(days=random_days, hours=random_hours, minutes=random_minutes)

                likes_to_create.append(
                    Like(
                        user=user,
                        post=post,
                        created=created_at,
                    )
                )

        Like.objects.all().delete()

        Like.objects.bulk_create(likes_to_create, ignore_conflicts=True)

        self.stdout.write(
            self.style.SUCCESS(
                f'Создано {len(likes_to_create)} лайков для {posts.count()} постов'
            )
        )

    def import_views(self, path=None):
        posts = Post.objects.all()

        for post in posts:
            post.views = random.randint(200, 500)
            post.save(update_fields=['views'])

        self.stdout.write(
            self.style.SUCCESS(f'✅ Обновлено просмотров для {posts.count()} постов')
        )
