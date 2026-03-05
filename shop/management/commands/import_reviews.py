import pandas as pd
from django.core.management.base import BaseCommand
from django.utils.dateparse import parse_datetime
from django.contrib.auth import get_user_model

from shop.models import Product, Review

User = get_user_model()


class Command(BaseCommand):
    help = "Импорт отзывов из Excel (email, name, rating, text, created_at)"

    def add_arguments(self, parser):
        parser.add_argument("path", type=str, help="Путь к Excel-файлу")

    def handle(self, *args, **options):
        path = options["path"]
        df = pd.read_excel(path)

        reviews_to_create = []
        skipped_no_product = 0

        for _, row in df.iterrows():
            product_name = str(row["name"]).strip()
            email = str(row["email"]).strip()

            product = Product.objects.filter(name=product_name).first()
            if not product:
                skipped_no_product += 1
                continue

            user, _ = User.objects.get_or_create(
                email=email,
                defaults={
                    "username": email,
                    "first_name": "",
                    "last_name": "",
                    "phone": f"000000{User.objects.count() + 1}",
                },
            )

            created_at = parse_datetime(str(row["created_at"]))
            if created_at is None:
                created_at = row["created_at"]

            reviews_to_create.append(
                Review(
                    product=product,
                    user=user,
                    rating=int(row["rating"]),
                    text=row["text"],
                    created_at=created_at,
                )
            )

        Review.objects.bulk_create(
            reviews_to_create,
            ignore_conflicts=True,
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Создано отзывов: {len(reviews_to_create)}, "
                f"пропущено без продукта: {skipped_no_product}"
            )
        )