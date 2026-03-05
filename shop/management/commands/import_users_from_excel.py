import pandas as pd

from django.core.management.base import BaseCommand
from shop.models import CustomUser


class Command(BaseCommand):
    help = "Импорт пользователей из Excel файла users_real_100.xlsx"

    def add_arguments(self, parser):
        parser.add_argument(
            "--path",
            type=str,
            default=r"D:\000 ДИПЛОМ\ГОТОВЫЕ ТАБЛИЦЫ\users_real_100.xlsx",
            help="Полный путь к Excel-файлу",
        )

    def handle(self, *args, **options):
        path = options["path"]
        df = pd.read_excel(path)

        created = 0
        for _, row in df.iterrows():
            email = row["email"]
            phone = str(row["phone"])

            if CustomUser.objects.filter(email=email).exists():
                self.stdout.write(f"Пропуск (email уже есть): {email}")
                continue
            if CustomUser.objects.filter(phone=phone).exists():
                self.stdout.write(f"Пропуск (phone уже есть): {phone}")
                continue

            user = CustomUser(
                username=email,
                email=email,
                first_name=row["first_name"],
                last_name=row["last_name"],
                phone=phone,
            )
            user.set_password(row["password"])
            user.save()
            created += 1

        self.stdout.write(self.style.SUCCESS(f"Создано пользователей: {created}"))
